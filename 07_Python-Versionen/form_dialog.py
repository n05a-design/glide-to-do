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
from types import SimpleNamespace

import interaction_policy as glide_interaction
from glide_shell import window_geometry
from glide_shell.custom_controls import ThemedAutoScrollbar

SCROLL_STEP = 16  # yscrollincrement: Tk rundet jede Bildlaufposition auf dieses Raster
TEXT_MARGIN = 8   # Abstand eines fokussierten Elements zum Rand des Sichtfelds
BAR_WIDTH = 10
CONTENT_MIN_HEIGHT = 96   # Resthöhe von Liste, Tabelle oder Textfeld in der Mindestgröße
MIN_SCREEN_SHARE = 0.88   # wie ListApp.DIALOG_MAX_SCREEN_SHARE
MIN_DIALOG_SIDE = 360     # kleiner begrenzt der Bildschirmanteil keinen Dialog
TASKBAR_RESERVE = 40      # untere Systemleiste, wo das System die nutzbare Fläche nicht nennt
MENU_BAR_RESERVE = 40     # Menüleiste von macOS: Höher gelegene Fenster schiebt das System darunter
MAX_TITLE_HEIGHT = 60     # größerer Abstand zwischen Rahmen und Inhalt ist keine Titelleiste
MAX_SIDE_FRAME = 20       # ebenso für den seitlichen Fensterrahmen
INNER_SCROLLERS = (tk.Text, tk.Listbox, tk.Canvas)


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


def on_settle(dialog, action):
    """Merkt eine Anpassung vor, die `settle` vor dem Zentrieren des Dialogs ausführt."""
    dialog._glide_settle = getattr(dialog, "_glide_settle", ()) + (action,)


def settle(dialog):
    """Legt die natürliche Größe fest; `_center_dialog` ruft das bei verborgenem Dialog auf."""
    dialog.update_idletasks()
    for action in getattr(dialog, "_glide_settle", ()):
        action()
    dialog.update_idletasks()


def _windows_monitor(window):
    """(nutzbare Fläche des Bildschirms unter `window`, Höhe einer Titelleiste) laut Windows."""
    import ctypes
    from ctypes import wintypes

    class MonitorInfo(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("monitor", wintypes.RECT), ("work", wintypes.RECT),
                    ("flags", wintypes.DWORD)]

    user32 = ctypes.WinDLL("user32")
    user32.MonitorFromWindow.argtypes = (wintypes.HWND, wintypes.DWORD)
    user32.MonitorFromWindow.restype = wintypes.HMONITOR
    user32.GetMonitorInfoW.argtypes = (wintypes.HMONITOR, ctypes.POINTER(MonitorInfo))
    info = MonitorInfo(size=ctypes.sizeof(MonitorInfo))
    nearest = 2
    if not user32.GetMonitorInfoW(user32.MonitorFromWindow(window.winfo_id(), nearest), ctypes.byref(info)):
        return None
    work = info.work
    # SM_CYCAPTION, SM_CYSIZEFRAME und SM_CXPADDEDBORDER ergeben den Rahmen über dem Inhalt,
    # SM_CXSIZEFRAME und SM_CXPADDEDBORDER den Rahmen an jeder Seite.
    title = sum(user32.GetSystemMetrics(index) for index in (4, 33, 92))
    side = sum(user32.GetSystemMetrics(index) for index in (32, 92))
    return (work.left, work.top, work.right - work.left - 2 * side, work.bottom - work.top), title


def usable_area(parent):
    """((links, oben, Breite, Höhe), Titelhöhe): Platz für einen Dialog über `parent`.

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
            monitor = _windows_monitor(parent)
            if monitor is not None:
                return monitor
        except (AttributeError, OSError, ValueError):
            pass
    title = max(0, min(parent.winfo_rooty() - parent.winfo_y(), MAX_TITLE_HEIGHT))
    side = max(0, min(parent.winfo_rootx() - parent.winfo_x(), MAX_SIDE_FRAME))
    x, y, width, height = _rectangle(parent)
    screen_width, screen_height = parent.winfo_screenwidth(), parent.winfo_screenheight()
    if 0 <= x + width // 2 < screen_width and 0 <= y + height // 2 < screen_height:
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
    width = min(max(width, dialog.winfo_reqwidth()), max(MIN_DIALOG_SIDE, int(dialog.winfo_screenwidth() * share)))
    height = min(max(height, dialog.winfo_reqheight()), max(MIN_DIALOG_SIDE, int(dialog.winfo_screenheight() * share)))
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


def build(dialog, theme, *, pad_x, pad_y, footer_gap=16):
    """Baut Bildlaufbereich und feste Aktionsleiste in `dialog`.

    Rückgabe: `.body` nimmt den Inhalt auf, `.footer` die Schaltflächen
    (außerhalb des Bildlaufs).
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

    armed = {"on": False, "width": 0}

    def fit(_event=None):
        if not dialog.winfo_exists():
            return
        need = outer.winfo_reqheight()
        if canvas.winfo_width() <= 1:
            # Noch nicht angezeigt (der Dialog wird vor der Platzierung verborgen): die
            # natürliche Größe folgt dem Inhalt, bevor Tk Ereignisse liefert.
            canvas.configure(height=need, width=outer.winfo_reqwidth())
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
        if canvas.winfo_reqheight() != need or canvas.winfo_reqwidth() != outer.winfo_reqwidth():
            canvas.configure(height=need, width=outer.winfo_reqwidth())

        if armed["width"] != width:
            # Beschriftungen, die der Breite folgen, melden ihre neue Höhe erst nach der
            # Anordnung; die feste Höhe des Bildlaufinhalts verdeckt diese Meldung.
            armed["width"] = width
            later(30, fit)

    outer.bind("<Configure>", fit)
    canvas.bind("<Configure>", fit)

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

    def wheel(event):
        step = -1 if getattr(event, "num", 0) == 4 or getattr(event, "delta", 0) > 0 else 1
        if not scrollbar.winfo_manager():
            return None
        if glide_interaction.inner_scroll_consumes(event.widget, (outer, dialog), canvas, step, INNER_SCROLLERS):
            return None
        canvas.yview_scroll(step, "units")
        return "break"

    dialog.bind("<FocusIn>", focus_in, add="+")
    for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
        dialog.bind(sequence, wheel, add="+")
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
