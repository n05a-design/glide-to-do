# SPDX-License-Identifier: MPL-2.0
"""Übersichten für Seiten, Notizen und Zeichnungen: Abschnitte, Zeilen und Suche.

Ein Abschnitt ist (Titel, Zeilen, Leertext) oder (Titel, Zeilen, Leertext,
Leeraktion); eine Zeile ist (Zusatz, Beschriftung, Befehl, Hinweis). `Zusatz`
baut einen Knopf davor – etwa den Stern der Seiten – oder ist None. Eine
Leeraktion (Text, Befehl) ersetzt den Leertext durch eine anklickbare
Aufforderung (UX-05).
"""
import sys
import tkinter as tk
from tkinter import font as tkfont

import i18n as glide_i18n
from content_search import search_key
from glide_shell import design_contract, text_fit


def matching_sections(sections, query):
    """Abschnitte mit den Zeilen, deren Name oder Hinweis alle Suchwörter enthält."""
    words = search_key(query).split()
    if not words:
        return list(sections)
    found = []
    for section in sections:
        rows = [row for row in section[1]
                if all(word in search_key(f"{row[1]} {row[3] or ''}") for word in words)]
        if rows:
            found.append((section[0], rows) + tuple(section[2:]))
    return found


def matching_entries(entries, query):
    """Listen und Ordner (Art, Eintrag), deren Titel alle Suchwörter enthält."""
    words = search_key(query).split()
    return [entry for entry in entries
            if all(word in search_key(entry[1].get("title") or "") for word in words)]


def search_hint(app):
    """Platzhalter des Suchfelds: was die Eingabe in dieser Ansicht bewirkt."""
    return {
        app.TEMPLATE_VIEW: lambda: glide_i18n.t("ui.sync_overview_search_hint.search_templates", "Vorlagen durchsuchen"),
        app.LIBRARY_VIEW: lambda: glide_i18n.t("ui.sync_overview_search_hint.search_library", "Listen und Ordner durchsuchen"),
        app.PAGES_VIEW: lambda: glide_i18n.t("ui.sync_overview_search_hint.search_pages", "Seiten durchsuchen"),
        app.NOTES_VIEW: lambda: glide_i18n.t("ui.sync_overview_search_hint.search_notes", "Notizen durchsuchen"),
        app.DRAWINGS_VIEW: lambda: glide_i18n.t("ui.sync_overview_search_hint.search_drawings", "Zeichnungen durchsuchen"),
    }.get(app.view_mode, lambda: glide_i18n.t(
        "ui.sync_overview_search_hint.search_everywhere_enter", "Global suchen · Enter"))()


def no_match_action(app):
    """Leere Suche als Aufforderung: dieselbe Anfrage im ganzen Bestand stellen."""
    text = (glide_i18n.t("side_view.status.no_matches", "Keine Treffer.") + " "
            + glide_i18n.t("ui.overview_pages.search_everywhere", "Überall suchen"))
    return text, app.submit_overview_search


def overview_row_height(app, font, row_role="row.standard", *, icon_height=None):
    """Kanonische Zeilenhöhe einer Übersichtszeile aus Rolle, Schriftmetrik und Symbolgröße (D125)."""
    try:
        linespace = tkfont.Font(root=app.root, font=font(10)).metrics("linespace")
    except (tk.TclError, AttributeError, TypeError):
        linespace = 0
    icon_h = design_contract.value("icon.default") if icon_height is None else icon_height
    return design_contract.row_height(row_role, linespace=max(0, int(linespace)), icon_height=icon_h)


def render_sections(app, parent, sections, font, *, row_role="row.standard"):
    """Alle Abschnitte einer Übersicht als eine Tabelle (29.09.2026).

    Knöpfe und Hinweise fluchten über alle Abschnitte: Vorher stand jede Zeile
    für sich, und ein langer Hinweis machte ihren Knopf kürzer als die übrigen.
    """
    theme = app.theme
    sections = matching_sections(sections, app.overview_search_var.get())
    table = tk.Frame(parent, bg=theme["card"])
    table.pack(fill="x")
    table.columnconfigure(1, weight=1)
    row_h = overview_row_height(app, font, row_role)
    gap_ctrl = design_contract.value("space.control")
    gap_hair = design_contract.value("space.hair")
    min_w = design_contract.value("width.content_min")
    number = 0
    if not sections:
        app.make_inline_action_label(table, *no_match_action(app)).grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(10, 4))
    for title, rows, empty, *action in sections:
        tk.Label(table, text=title, bg=theme["card"], fg=theme["text"], font=font(13, "bold"),
                 anchor="w").grid(row=number, column=0, columnspan=3, sticky="ew", pady=(10, 4))
        number += 1
        if not rows:
            text, command = action[0] if action and action[0] else (empty, None)
            app.make_inline_action_label(table, text, command).grid(
                row=number, column=0, columnspan=3, sticky="ew", pady=(0, 4))
            number += 1
        for extra, label, command, hint in rows:
            if extra is not None:
                extra(table).grid(row=number, column=0, padx=(0, gap_ctrl), pady=gap_hair)
            button = app._make_dialog_button(table, label, command, "muted", width=min_w, height=row_h)
            button.text_anchor = "w"
            # Ein Objektname ist keine Knopfbeschriftung: Er nutzt die Zeile (H4, D61).
            button.text_limit = sys.maxsize
            button.grid(row=number, column=1, sticky="ew", pady=gap_hair)
            if hint:
                tk.Label(table, text=hint, bg=theme["card"], fg=theme["muted"], font=font(9),
                         anchor="e").grid(row=number, column=2, sticky="e", padx=(gap_ctrl, 0), pady=gap_hair)
            number += 1
    return table


def inline_action_label(theme, master, text, command, font, wraplength=640, bg_key="card"):
    """Ein Leertext, der selbst die Handlung ist: Akzentfarbe, Handzeiger, Klick, Enter und Leertaste."""
    if command is None:
        return tk.Label(master, text=text, bg=theme[bg_key], fg=theme["muted"], font=font(10),
                        anchor="w", justify="left", wraplength=wraplength)
    accent = theme.get("ui_accent", theme["accent"])
    label = tk.Label(master, text=text, bg=theme[bg_key], fg=accent, font=font(10, "bold"), anchor="w",
                     justify="left", wraplength=wraplength, cursor="hand2", takefocus=1, highlightthickness=1,
                     highlightbackground=theme[bg_key], highlightcolor=accent)
    # Der Fokusrahmen zählt zum Rand: Der Text beginnt trotzdem auf der Achse der Überschriften.
    label.configure(padx=max(0, int(str(label.cget("padx"))) - 1))
    label._accessible_name = text

    def run(_event=None):
        command()
        return "break"
    for sequence in ("<Button-1>", "<Return>", "<space>", "<KP_Enter>"):
        label.bind(sequence, run)
    label._inline_command = command
    return label


def align_labels(root, content, reference, inset=2):
    """Gleicher Textbeginn auf jeder Plattform: Tk gibt Beschriftungen am Mac und unter Windows
    einen breiteren Standardrand; die Zeilenhöhe bleibt unverändert."""
    probe = tk.Label(reference)
    top = int(str(probe.cget("pady"))) + int(str(probe.cget("bd")))
    probe.destroy()
    for option, value in (("borderWidth", 1), ("padX", inset - 1), ("padY", max(0, top - 1))):
        root.option_add(f"*{content}*Label.{option}", value)


def pack_page(app):
    """Inhalt und Fußaktionen einer Übersicht einpacken, die Aktionen vor dem Inhalt.

    Sonst nimmt der Inhalt ihnen bei wenig Höhe den Platz (HQA-024). Kachelseiten
    behalten den Abstand der Startseite; eine Inhaltskarte steht wie in Listen
    10 px unter der Suchzeile (Inhaberauftrag 02.11.2026).
    """
    frame, actions = app.home_frame, app.template_actions
    if app.view_mode in (app.TEMPLATE_VIEW, app.LIBRARY_VIEW) or (
            app.view_mode == app.HOME_VIEW and app.home_mode() != "tiles"):
        order = {"before": frame} if frame.winfo_manager() == "pack" else {}
        actions.pack(side="bottom", fill="x", pady=(8, 0), **order)
    card = app.view_mode in (app.PAGES_VIEW, app.NOTES_VIEW, app.DRAWINGS_VIEW)
    frame.pack(fill="both", expand=True, pady=(app.CONTENT_TOOLBAR_GAP if card else app.HOME_EDGE_GAP, 0))


def finish_page(app, card):
    """Übersicht fertigstellen: Mausrad, Bildlaufbereich und Rollstand.

    Der Inhalt meldet eine neue Höhe erst, wenn er sichtbar ist. Nach dem Rollen
    lag eine kürzere Trefferliste sonst über dem Bild, zu sehen war eine leere
    Fläche. Eine neue Ansicht oder Suche beginnt oben, ein Neuaufbau bleibt stehen.
    """
    app._bind_home_wheel(card)
    page = (app.view_mode, app.overview_search_var.get())
    position = app.home_canvas.yview()[0] if getattr(app, "_home_rendered_view", None) == page else 0
    app._home_rendered_view = page
    app.home_content.update_idletasks()
    app._layout_home_canvas()
    app.home_canvas.yview_moveto(position)


def requested_width(app, row, replace=None):
    """Wunschbreite einer Werkzeugzeile; `replace` setzt für einzelne Elemente eine andere Breite ein."""
    total = 0
    for widget in row.pack_slaves():
        padding = app.root.tk.splitlist(str(widget.pack_info().get("padx", 0)).strip("()").replace(",", " "))
        width = (replace or {}).get(widget)
        total += (app.packed_width(widget) if width is None else width) + sum(
            int(value) for value in (padding * 2 if len(padding) == 1 else padding))
    return total


def requested_height(app, row):
    """Wunschhöhe einer Werkzeugzeile aus ihren Elementen; der Rahmen selbst meldet sie erst verzögert."""
    heights = [0]
    for widget in row.pack_slaves():
        padding = app.root.tk.splitlist(str(widget.pack_info().get("pady", 0)).strip("()").replace(",", " "))
        heights.append(widget.winfo_reqheight() + sum(
            int(value) for value in (padding * 2 if len(padding) == 1 else padding)))
    return max(heights)


def settle_header(app):
    """Kopfhöhe nach einem Schriftwechsel noch einmal messen.

    Die erste Messung läuft mitten im Umbau. Einige Beschriftungen haben dann noch
    die alte Höhe, und die feste Kopfhöhe behielte sie. Ein Zeitgeber statt
    `after_idle`, weil der Umbau selbst Leerlaufaufgaben abarbeitet.
    """
    def measure():
        app._header_fixed_height = app._subtitle_fixed_height = 0
        app.schedule_fixed_layout_sync()
    app.after_scope().after(1, measure)


def search_field_width(app, font_object):
    """Breite, in der das Suchfeld seinen Platzhalter ganz zeigt."""
    return (font_object(root=app.root, font=app.search_entry.cget("font")).measure(app.search_placeholder_text)
            + 2 * app.search_border.inner_pad_x)


def toolbar_stacked(app, font_object, compact=44, gap=8):
    """True, wenn Eingabe und Suche nicht mehr nebeneinander passen.

    Bei großer Schrift nimmt die Eingabezeile auch die Kopfknöpfe auf. Eine feste
    Grenze übersah das, und vom Suchfeld blieben unter Windows 2 px. „Anzeige“ und
    Zeitraum zählen als Symbol: Sie sind nur ausgeschrieben, wenn schon Platz ist,
    und hielten sonst nach einem Sprung auf ein breites Fenster beide Zeilen fest.
    """
    if not all(row.winfo_manager() == "pack" for row in (app.input_frame, app.search_frame)):
        return False
    needed = requested_width(app, app.input_frame) + gap + requested_width(app, app.search_frame, {
        app.search_border: search_field_width(app, font_object), app.journal_filter_button: compact, app.detail_button: compact})
    return app.content_toolbar.winfo_width() < max(app.TOOLBAR_ONE_ROW_WIDTH, needed)


def period_button_layout(row, others, full, compact, field):
    """True, wenn der Zeitraum neben dem Suchfeld nur noch als Symbol passt."""
    return 1 < row < others + full + field and full > compact


def sync_period_button(app, button, font_object, compact=44, gap=8):
    """Notizbuch: Zeitraum als Text; fehlt dem Suchfeld der Platz, als Symbol mit Hinweis (H8)."""
    folder = app.active_folder_id
    text = app.journal_filter_text(folder)
    measure = app.root.tk.call
    full = max(190, int(measure("font", "measure", button.font, text)) + button.TEXT_INSET)
    others = sum(app.packed_width(widget) + gap for widget in app.search_frame.pack_slaves()
                 if widget not in (button, app.search_border))
    field = search_field_width(app, font_object) + 3 * gap
    # Gerechnet wird mit Wunschbreiten: Die gemessene Zeile hängt davon ab, was der
    # Knopf gerade zeigt, und dieselbe Fensterbreite ergäbe je nach Weg Text oder Symbol.
    row = app.content_toolbar.winfo_width()
    if app.input_frame.winfo_manager() == "pack" and not toolbar_stacked(app, font_object, compact, gap):
        row -= requested_width(app, app.input_frame) + gap
    narrow = period_button_layout(row, others, full, compact, field)
    label, width = (app.ICONS["calendar"], compact) if narrow else (text, full)
    if button.text != label:
        button.min_width = compact
        button.set_text(label)
    if int(button.cget("width")) != width:
        button.configure(width=width)
    # Das Symbol allein sagt nicht, dass gefiltert wird; dann trägt es die Auswahlfarbe.
    marked = narrow and any(app.journal_filter_range(folder))
    button.set_active(app.theme["selection"] if marked else None, app.theme["selection_text"] if marked else None,
                      keep_on_hover=True)
    button._accessible_name = text
    app.add_tooltip(button, text + " – " + glide_i18n.t(
        "ui.create_ui.entries_of_one_day", "Einträge eines Tages oder eines Zeitraums – beide Grenztage zählen mit"))


def banner_rows(width, text_width, buttons, gap=6):
    """Spalten der Knopfreihe eines Hinweises: 0 = neben dem Text, sonst darunter."""
    if width >= text_width + sum(buttons) + gap * len(buttons):
        return 0
    return len(buttons) if width >= sum(buttons) + gap * (len(buttons) - 1) else 1


def arrange_banner(banner, label, buttons, inset=14, gap=6, text_width=200):
    """Hinweis links, Aktionen rechts; bei wenig Breite stehen die Aktionen darunter (HQA-024)."""
    def arrange(_event=None):
        width = banner.winfo_width()
        if width <= 1:
            return
        columns = banner_rows(width - 2 * inset, text_width, [int(button.cget("width")) for button in buttons], gap)
        state = (columns, buttons)
        if state == getattr(banner, "_arranged", None):
            return
        banner._arranged = state
        for widget in banner.grid_slaves():
            widget.grid_forget()
        banner.columnconfigure(0, weight=0 if columns else 1)
        banner.columnconfigure(len(buttons), weight=1 if columns else 0)
        label.grid(row=0, column=0, columnspan=len(buttons) + 1 if columns else 1, sticky="ew",
                   padx=(inset, inset if columns else 8), pady=(8, 0) if columns else 8)
        for index, button in enumerate(buttons):
            row, column = (1 + index // columns, index % columns) if columns else (0, index + 1)
            button.grid(row=row, column=column, sticky="w", pady=(8, 0) if columns else 8,
                        padx=(inset if columns and not column else 0, gap if columns or button is not buttons[-1] else inset))

    banner.bind("<Configure>", arrange)
    arrange()


def fit_action(button):
    """Fußaktion mindestens so breit wie ihre Beschriftung; bei großer Schrift fehlte sonst das Datumsende."""
    button.fit_text = True
    button._fit_width()
    return button


def compact_actions(app, specs):
    """Fußaktionen einer Kachelseite: Bei sehr niedrigem Fenster stehen die hinteren unter „Mehr“."""
    specs = tuple(specs)
    # Die gemeldete Stufe, nicht die Fensterhöhe: Tk 9 nennt am Mac während der
    # Größenänderung noch die alte Höhe, die Knöpfe blieben sonst eine Stufe zurück.
    if (getattr(app, "_height_density", None) or app.height_density()) != "minimal" or len(specs) <= 3:
        return specs
    # Die bestätigende Aktion bleibt immer sichtbar, auch wenn sie hinten steht.
    first = sorted(range(len(specs)), key=lambda index: specs[index][2] != "confirm")[:2]
    shown = tuple(specs[index] for index in sorted(first))
    rest = tuple(spec for index, spec in enumerate(specs) if index not in first)
    if getattr(app, "_page_more_specs", None) != rest:
        app._page_more_specs = rest

        def show_menu():
            # Wochenschritte sind namenlose Aufrufe; das Menü verlangt für sie eine Kennung.
            menu = app.build_menu(app.root, tuple(
                (text.replace(" ▾", " …"), command, "", f"overview.more.{index}")
                if getattr(command, "__name__", "<lambda>") == "<lambda>" else (text.replace(" ▾", " …"), command)
                for index, (text, command, *_) in enumerate(rest)))
            app._popup_at_widget(menu, app.template_actions)
        app._page_more_command = show_menu
    return shown + ((glide_i18n.t("editor.toolbar.more", "Mehr") + " ▾", app._page_more_command, "muted", 90),)


def table_gap(width, content, columns, smallest=6, usual=18):
    """Spaltenabstand einer kleinen Tabelle: der übliche, bei wenig Breite ein engerer."""
    return max(smallest, min(usual, (width - content) // max(1, columns - 1)))


def fit_table_gaps(table, columns):
    """Rückt Spalten zusammen, statt die letzte abzuschneiden (HQA-024)."""
    widths = [max((cell.winfo_reqwidth() for cell in table.grid_slaves(column=column)), default=0)
              for column in range(columns)]

    def fit(event=None):
        gap = table_gap(event.width, sum(widths), columns) if event else 18
        if gap != getattr(table, "_column_gap", None):
            table._column_gap = gap
            for column in range(columns - 1):
                table.columnconfigure(column, pad=gap)

    fit()
    table.bind("<Configure>", fit)


def fit_path(path, measure, width, separator=" › "):
    """Pfad einpassen: Zuerst fallen die obersten Ordner, der nächste bleibt am längsten lesbar."""
    if measure(path) <= width:
        return path
    parts = path.split(separator)
    while len(parts) > 1:
        parts.pop(0)
        short = "…" + separator + separator.join(parts)
        if measure(short) <= width:
            return short
        path = short
    return text_fit.fit(path, measure, width)


def clear_home_content(app, *, keep=(), destroy_library=False):
    """Leert `home_content` unter Erhalt explizit übergebener Widgets."""
    kept = {keep} if hasattr(keep, "winfo_exists") else {w for w in keep if w is not None}
    for widget in app.home_content.winfo_children():
        if widget in kept:
            continue
        widget.destroy()
    if destroy_library:
        app._library_card_cache = None
