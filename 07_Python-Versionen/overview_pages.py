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

import i18n as glide_i18n
from content_search import search_key
from glide_shell import text_fit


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


def render_sections(app, parent, sections, font):
    """Alle Abschnitte einer Übersicht als eine Tabelle (29.09.2026).

    Knöpfe und Hinweise fluchten über alle Abschnitte: Vorher stand jede Zeile
    für sich, und ein langer Hinweis machte ihren Knopf kürzer als die übrigen.
    """
    theme = app.theme
    sections = matching_sections(sections, app.overview_search_var.get())
    table = tk.Frame(parent, bg=theme["card"])
    table.pack(fill="x")
    table.columnconfigure(1, weight=1)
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
                extra(table).grid(row=number, column=0, padx=(0, 8), pady=2)
            button = app._make_dialog_button(table, label, command, "muted", width=420, height=34)
            button.text_anchor = "w"
            # Ein Objektname ist keine Knopfbeschriftung: Er nutzt die Zeile (H4, D61).
            button.text_limit = sys.maxsize
            button.grid(row=number, column=1, sticky="ew", pady=2)
            if hint:
                tk.Label(table, text=hint, bg=theme["card"], fg=theme["muted"], font=font(9),
                         anchor="e").grid(row=number, column=2, sticky="e", padx=(8, 0), pady=2)
            number += 1
    return table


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
    field = (font_object(root=app.root, font=app.search_entry.cget("font")).measure(app.search_placeholder_text)
             + app.search_border.winfo_reqwidth() - app.search_entry.winfo_reqwidth() + gap + 2 * gap)
    narrow = period_button_layout(app.search_frame.winfo_width(), others, full, compact, field)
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


def compact_actions(app, specs):
    """Fußaktionen einer Kachelseite: Bei sehr niedrigem Fenster stehen die hinteren unter „Mehr“."""
    specs = tuple(specs)
    if app.height_density() != "minimal" or len(specs) <= 3:
        return specs
    # Die bestätigende Aktion bleibt immer sichtbar, auch wenn sie hinten steht.
    first = sorted(range(len(specs)), key=lambda index: specs[index][2] != "confirm")[:2]
    shown = tuple(specs[index] for index in sorted(first))
    rest = tuple(spec for index, spec in enumerate(specs) if index not in first)
    if getattr(app, "_page_more_specs", None) != rest:
        app._page_more_specs = rest

        def show_menu():
            menu = app.build_menu(app.root, tuple((text.replace(" ▾", " …"), command) for text, command, *_ in rest))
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
