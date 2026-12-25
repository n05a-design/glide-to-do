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
import sys
import tkinter as tk
from tkinter import ttk
from types import SimpleNamespace

import interaction_policy as glide_interaction
from glide_shell import window_geometry
from glide_shell.custom_controls import ThemedAutoScrollbar
from glide_shell.workspaces import touchpad_vertical

WHEEL_STEPS = 3   # Schritte je Raststufe des Mausrads, rund drei Textzeilen
SCROLL_STEP = 16  # yscrollincrement: Tk rundet jede Bildlaufposition auf dieses Raster
TEXT_MARGIN = 8   # Abstand eines fokussierten Elements zum Rand des Sichtfelds
BAR_WIDTH = 10
CONTENT_MIN_HEIGHT = 96   # Resthöhe von Liste, Tabelle oder Textfeld in der Mindestgröße
MIN_SCREEN_SHARE = 0.88   # wie ListApp.DIALOG_MAX_SCREEN_SHARE
MIN_DIALOG_SIDE = 360     # kleiner begrenzt der Bildschirmanteil keinen Dialog
TASKBAR_RESERVE = 40      # untere Systemleiste, wo das System die nutzbare Fläche nicht nennt
MENU_BAR_RESERVE = 40     # Menüleiste von macOS: Höher gelegene Fenster schiebt das System darunter
MENU_BAR_MIN = 24         # niedrigste Menüleiste von macOS
MAX_TITLE_HEIGHT = 60     # größerer Abstand zwischen Rahmen und Inhalt ist keine Titelleiste
MAX_SIDE_FRAME = 20       # ebenso für den seitlichen Fensterrahmen
SETTLED_AFTER_MS = 250    # bis dahin hat das Fenstersystem die angeforderte Lage übernommen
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


def follow_width(label, least=120):
    """Der Umbruch einer Beschriftung folgt ihrer eigenen Breite."""
    label.bind("<Configure>", lambda event: label.configure(wraplength=max(least, event.width - TEXT_MARGIN)), add="+")


def note(parent, theme, text, font, *, color="muted", side="left"):
    """Erläuterung in einem Formular: bricht an der verfügbaren Breite um, statt abzuschneiden."""
    label = tk.Label(parent, text=text, bg=theme["bg"], fg=theme[color], font=font,
                     anchor="e" if side == "right" else "w", justify=side, wraplength=300)
    follow_width(label)
    return label


def row_height(linespace):
    """Zeilenhöhe der Dialogtabellen: 38 px, bei größerer Schrift deren Zeilenabstand mit Rand."""
    return max(38, linespace + 8)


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


def _windows_monitor(window, rectangle=None):
    """(nutzbare Fläche des Bildschirms unter `window` oder `rectangle`, Höhe einer Titelleiste) laut Windows."""
    import ctypes
    from ctypes import wintypes

    class MonitorInfo(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("monitor", wintypes.RECT), ("work", wintypes.RECT),
                    ("flags", wintypes.DWORD)]

    user32 = ctypes.WinDLL("user32")
    user32.MonitorFromWindow.argtypes = (wintypes.HWND, wintypes.DWORD)
    user32.MonitorFromWindow.restype = wintypes.HMONITOR
    user32.GetMonitorInfoW.argtypes = (wintypes.HMONITOR, ctypes.POINTER(MonitorInfo))
    user32.MonitorFromRect.argtypes = (ctypes.POINTER(wintypes.RECT), wintypes.DWORD)
    user32.MonitorFromRect.restype = wintypes.HMONITOR
    info = MonitorInfo(size=ctypes.sizeof(MonitorInfo))
    nearest = 2
    if rectangle is None:
        monitor = user32.MonitorFromWindow(window.winfo_id(), nearest)
    else:
        x, y, width, height = rectangle
        monitor = user32.MonitorFromRect(ctypes.byref(wintypes.RECT(x, y, x + width, y + height)), nearest)
    if not user32.GetMonitorInfoW(monitor, ctypes.byref(info)):
        return None
    work = info.work
    # SM_CYCAPTION, SM_CYSIZEFRAME und SM_CXPADDEDBORDER ergeben den Rahmen über dem Inhalt,
    # SM_CXSIZEFRAME und SM_CXPADDEDBORDER den Rahmen an jeder Seite.
    title = sum(user32.GetSystemMetrics(index) for index in (4, 33, 92))
    side = sum(user32.GetSystemMetrics(index) for index in (32, 92))
    return (work.left, work.top, work.right - work.left - 2 * side, work.bottom - work.top), title


def _mac_area(parent, title):
    """Nutzbare Fläche unter macOS samt Dock oder None (mehrere Bildschirme, unbekannt).

    Ohne eigene Vorgabe nennt Tk Aqua als größte Fenstergröße die sichtbare
    Fläche ohne Menüleiste und Dock, vereinigt über alle Bildschirme und
    abzüglich der Titelleiste. Auf welcher Seite ein seitliches Dock steht,
    sagt sie nicht; dann bleiben beide Seiten frei.
    """
    probe = tk.Toplevel(parent)
    try:
        probe.withdraw()
        width, height = probe.maxsize()
    finally:
        probe.destroy()
    screen_width, screen_height = parent.winfo_screenwidth(), parent.winfo_screenheight()
    side = screen_width - width
    height = min(height + title, screen_height - MENU_BAR_MIN) + MENU_BAR_MIN - MENU_BAR_RESERVE
    if not (0 <= side < screen_width // 4 and screen_height // 2 < height < screen_height):
        return None
    return side, MENU_BAR_RESERVE, screen_width - 2 * side, height


def usable_area(parent, rectangle=None):
    """((links, oben, Breite, Höhe), Titelhöhe): Platz für einen Dialog über `parent`.

    `rectangle` (links, oben, Breite, Höhe) fragt statt nach der jetzigen nach einer künftigen Lage.

    Windows nennt die Fläche ohne Taskleiste für den Bildschirm, auf dem
    `parent` steht. Sonst gilt Tks Bildschirm abzüglich der Systemleisten.
    Steht `parent` mit der Mitte daneben, also auf einem weiteren Bildschirm,
    den Tk nicht meldet, reicht die Fläche bis an dessen Ränder; der Dialog
    spränge sonst auf den Hauptbildschirm.

    Tk legt mit `geometry` die Außenkante fest, die Breite zählt aber nur den
    Inhalt. Die Fläche ist deshalb um beide seitlichen Fensterrahmen schmaler.
    """
    if sys.platform == "win32":
        try:
            monitor = _windows_monitor(parent, rectangle)
            if monitor is not None:
                return monitor
        except (AttributeError, OSError, ValueError):
            pass
    title = max(0, min(parent.winfo_rooty() - parent.winfo_y(), MAX_TITLE_HEIGHT))
    side = max(0, min(parent.winfo_rootx() - parent.winfo_x(), MAX_SIDE_FRAME))
    x, y, width, height = rectangle or _rectangle(parent)
    screen_width, screen_height = parent.winfo_screenwidth(), parent.winfo_screenheight()
    if 0 <= x + width // 2 < screen_width and 0 <= y + height // 2 < screen_height:
        if sys.platform == "darwin":
            area = _mac_area(parent, title)
            if area is not None:
                return area, title
        top = MENU_BAR_RESERVE if sys.platform == "darwin" else 0
        return (0, top, screen_width - 2 * side, screen_height - TASKBAR_RESERVE - top), title
    left, top = min(0, x), min(0, y - title)
    return (left, top, max(screen_width, x + width) - left - 2 * side, max(screen_height, y + height) - top), title


def _rectangle(window):
    return window.winfo_rootx(), window.winfo_rooty(), window.winfo_width(), window.winfo_height()


def place(dialog, parent, width=0, height=0, *, anchor=None, share=MIN_SCREEN_SHARE):
    """Größe und Lage eines Dialogs: vollständig auf der nutzbaren Fläche des Bildschirms.

    Der eine Weg für alle Dialoge, mit und ohne eigene Größenvorgabe. Eine
    Mindestgröße, die nicht auf den Bildschirm passt, wird verkleinert: Der
    Inhalt hat Bildlauf, unerreichbare Schaltflächen haben keinen Ausweg.
    """
    area, title = usable_area(parent)
    width, height = dialog._glide_wanted_size = (max(width, dialog.winfo_reqwidth()),
                                                 max(height, dialog.winfo_reqheight()))
    width = min(width, max(MIN_DIALOG_SIDE, int(dialog.winfo_screenwidth() * share)))
    height = min(height, max(MIN_DIALOG_SIDE, int(dialog.winfo_screenheight() * share)))
    least = limit_minsize(dialog, area, title)
    placed = window_geometry.place_over(max(width, least[0]), max(height, least[1]), _rectangle(parent), area, title,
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
        wished_size, wished_position = getattr(dialog, "_glide_wished", (None, None))
        closed = (*(wished_size if wished_size and shown[:2] == size else size),
                  *(wished_position if wished_position and shown[2:] == position else position))
    dialog._glide_closed_at = closed, _rectangle(parent)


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
        now = _rectangle(parent)
        shift = now[0] - before[0], now[1] - before[1]
        if shift == (0, 0):
            return
        anchor = closed[2] + shift[0], closed[3] + shift[1]
    wished = getattr(dialog, "_glide_minsize_before_limit", None)
    if wished is not None:
        dialog.minsize(*wished)  # die Verkleinerung galt dem vorherigen Bildschirm
    dialog._glide_wished = (width, height) if sized else None, anchor
    place(dialog, parent, width, height, anchor=anchor, share=share)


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


def build(dialog, theme, *, pad_x, pad_y, footer_gap=16, fluid=False, open_height=None):
    """Baut Bildlaufbereich und feste Aktionsleiste in `dialog`.

    Rückgabe: `.body` nimmt den Inhalt auf, `.footer` die Schaltflächen
    (außerhalb des Bildlaufs). `fluid`: Der Inhalt ordnet sich jeder Breite
    unter (Raster stapeln, Texte brechen um) und verlangt deshalb keine eigene;
    der Aufrufer legt Mindest- und Öffnungsbreite fest. `open_height` begrenzt
    die Höhe des Inhalts beim Öffnen (dehnbare Tabellen); der Rest liegt im Bildlauf.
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
    window = canvas.create_window((0, 0), window=outer, anchor="nw")
    body = tk.Frame(outer, bg=background)
    body.pack(fill="both", expand=True, padx=pad_x, pady=(pad_y, 0))
    # Ohne gesetzten Anfangsfokus beginnt Tab im Inhalt, nicht bei den Schaltflächen
    # (Tk folgt der Stapelreihenfolge der Geschwister).
    footer.lift()

    armed = {"on": False, "width": 0, "need": 0, "job": None}

    def wanted_width():
        return 1 if fluid else outer.winfo_reqwidth()

    def wanted_height(need):
        return need if open_height is None else min(need, open_height)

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
                scrollbar.pack(side="right", fill="y", before=canvas)
                # Die Leiste steht im rechten Rand: Der Inhalt behält Breite und Flucht zur Aktionsleiste.
                body.pack_configure(padx=(pad_x, max(0, pad_x - BAR_WIDTH)))
        elif scrollbar.winfo_manager():
            scrollbar.pack_forget()
            body.pack_configure(padx=pad_x)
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
            if widget.winfo_rooty() + widget.winfo_height() <= canvas.winfo_rooty() + canvas.winfo_height():
                return
        top = widget.winfo_rooty() - outer.winfo_rooty()
        total = float(canvas.cget("scrollregion").split()[3])
        wanted = glide_interaction.scroll_target(top, top + widget.winfo_height(), canvas.canvasy(0),
                                                 canvas.winfo_height(), total, SCROLL_STEP, TEXT_MARGIN)
        if wanted is not None:
            canvas.yview_moveto(wanted)
            canvas.update_idletasks()
            # Die Schrittweite kann den letzten Rest verfehlen: dann bis zum Ende scrollen.
            if widget.winfo_rooty() + widget.winfo_height() > canvas.winfo_rooty() + canvas.winfo_height():
                canvas.yview_moveto(1.0)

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
