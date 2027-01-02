# SPDX-License-Identifier: MPL-2.0
"""T420, M3.4.4: Hauptansichten verlieren weder Inhalt noch Bedienbarkeit (H4 bis H8).

Künstliche Daten in einem temporären Ordner.
"""
import sys
import tkinter as tk
import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tests/integration"))
from test_schutzrunde import Lauf

LONG = "Reisestempel und Lichtwechsel am Abend"
TASK = "Fotoauswahl für das Titelbild treffen"


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


class Hauptansichten(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(prefix="glide-hauptansichten-")
        self.addCleanup(folder.cleanup)
        self.run_ = Lauf(REPO / "src/glide/app.pyw", folder.name)
        self.addCleanup(self.run_.ende)
        self.app, self.root, self.mod = self.run_.app, self.run_.root, self.run_.mod
        app = self.app
        book = app.new_folder_object("Fotobuch", folder_kind="journal")
        outer = app.new_folder_object("Stadtlicht Fotoreise")
        inner = app.new_folder_object("Vorbereitung und Planung", parent_id=outer["id"])
        app.folders.extend([book, outer, inner])
        self.book = book["id"]
        day = (date.today() - timedelta(days=3)).isoformat()
        app.lists.extend([
            app.new_list_object(LONG, list_kind=app.LIST_KIND_NOTE),
            app.new_list_object("Packliste", list_kind=app.LIST_KIND_NOTE),
            app.new_list_object(LONG, list_kind=app.LIST_KIND_PAGE),
            app.new_list_object("Wegbeschreibung", list_kind=app.LIST_KIND_PAGE, folder_id=outer["id"]),
            app.new_list_object(LONG, list_kind=app.LIST_KIND_DRAWING),
            app.new_list_object("Lageplan", list_kind=app.LIST_KIND_DRAWING),
            app.new_list_object("Reiseplan mit Zwischenhalten", folder_id=inner["id"],
                                items=[app.new_item(TASK, due=day)]),
        ])
        self.views = {"notes": (app.set_notes_view, "Packliste"), "pages": (app.set_pages_view, "Wegbeschreibung"),
                      "drawings": (app.set_drawings_view, "Lageplan")}
        self.size(1360, 860)

    def small_screen(self, width, height):
        """Bildschirm, auf dem Glides Mindestgröße auf diese Fläche sinkt (HQA-024)."""
        area = patch.object(self.mod.glide_form, "usable_area",
                            lambda _parent, _rectangle=None: ((0, 0, width, height), 0))
        area.start()
        self.addCleanup(area.stop)
        self.mod.glide_main_window.limit(self.root)
        self.root.minsize(min(width, self.mod.glide_compact.NORMAL_FLOOR[0]), height)

    def size(self, width, height, font="mittel"):
        app = self.app
        self.root.geometry(f"{width}x{height}+10+10")
        if app.settings.get("ui_font_size", "mittel") != font:
            app.settings["ui_font_size"] = font
            app._header_cap_font = app._header_subtitle_font = None
            app.apply_ui_font()
        self.idle()

    def idle(self):
        self.run_.idle(6)
        self.assertEqual(self.run_.errors, [])

    def rows(self):
        """Objektzeilen der Übersicht (linksbündige Knöpfe)."""
        return [widget for widget in descendants(self.app.home_content)
                if isinstance(widget, self.mod.RoundedButton) and widget.text_anchor == "w"]

    def left(self, widget):
        return widget.winfo_rootx() - self.root.winfo_rootx()

    # H4
    def test_object_names_use_the_row(self):
        for name, (show, _other) in self.views.items():
            with self.subTest(view=name):
                show()
                self.idle()
                row = next(widget for widget in self.rows() if LONG in widget.text)
                self.assertIn(LONG, row.display_text)
        self.size(860, 700, "sehr_gross" if "sehr_gross" in self.app.UI_FONT_SIZE_CHOICES else "gross")
        for name, (show, _other) in self.views.items():
            with self.subTest(view=name, size="small"):
                show()
                self.idle()
                for row in self.rows():
                    box = row.bbox("all")
                    self.assertLessEqual(row.text_width(), row.winfo_width() - 14, (row.display_text, box))

    def test_action_buttons_keep_their_limit(self):
        button = self.app._make_dialog_button(self.root, LONG, lambda: None, "muted", width=700)
        button.pack()
        self.idle()
        self.assertLessEqual(len(button.display_text), self.mod.glide_design.BUTTON_TEXT_MAX_CHARS)

    def test_page_actions_show_their_whole_label(self):
        largest = list(self.app.UI_FONT_SIZE_CHOICES)[-1]
        self.app.open_calendar_view()
        for width, height, font in ((860, 700, "mittel"), (860, 700, largest), (1360, 860, largest)):
            with self.subTest(width=width, font=font):
                self.size(width, height, font)
                self.app.open_calendar_view()
                self.idle()
                buttons = [widget for widget in descendants(self.app.template_actions)
                           if isinstance(widget, self.mod.RoundedButton)]
                self.assertTrue(buttons)
                self.assertEqual([button.display_text for button in buttons], [button.text for button in buttons])

    def test_home_layout_keeps_the_width_of_a_nested_resize(self):
        """Der Neuaufbau kann eine Größenänderung verarbeiten; die alte Breite darf danach nicht zurückkehren."""
        app = self.app
        app.set_home_view()
        self.idle()
        rebuild = app.refresh_home

        def rebuild_while_resizing():
            rebuild()
            self.root.geometry("1100x860")
            self.root.update()
        with patch.object(app, "refresh_home", rebuild_while_resizing):
            app._home_columns_rendered = None
            app._layout_home_canvas()
        self.assertEqual(int(app.home_canvas.itemcget(app._home_window, "width")), app.home_canvas.winfo_width())
        self.idle()

    # H5
    def test_task_comes_before_its_path(self):
        app = self.app
        app.set_overdue_view()
        self.idle()
        texts = [app.tree.item(row, "text") for row in app.tree.get_children("")]
        text = next(text for text in texts if TASK in text)
        self.assertLess(text.index(TASK), text.index("Reiseplan"))
        inbox = next(entry for entry in app.lists if entry.get("system_role") == "inbox")
        inbox["items"].append(app.new_item("Eingangsnotiz sortieren"))
        app.set_plan_day_view()
        self.idle()
        rows = app.tree.get_children(app.PLAN_INBOX_HEADING_ROW_ID)
        text = next(app.tree.item(row, "text") for row in rows if "Eingangsnotiz" in app.tree.item(row, "text"))
        self.assertTrue(text.startswith("Eingangsnotiz sortieren"), text)

    # H6
    def test_overviews_carry_the_search(self):
        app = self.app
        app.set_home_view()
        self.idle()
        height, left = app.header_card.winfo_height(), self.left(app.overview_search_entry)
        for name, (show, other) in self.views.items():
            with self.subTest(view=name):
                show()
                self.idle()
                self.assertTrue(app.overview_search_entry.winfo_ismapped())
                self.assertEqual((app.header_card.winfo_height(), self.left(app.overview_search_entry)), (height, left))
                self.assertIn(LONG, " ".join(row.text for row in self.rows()))
                app.overview_search_var.set(other.lower())
                self.idle()
                rows = self.rows()
                self.assertTrue(rows)
                self.assertTrue(all(other in row.text for row in rows), [row.text for row in rows])
                app.overview_search_var.set("gibt es nicht")
                self.idle()
                self.assertEqual(self.rows(), [])
                self.assertIn("Keine Treffer", " ".join(str(widget.cget("text")) for widget in descendants(app.home_content)
                                                        if isinstance(widget, tk.Label)))
                with patch.object(app, "show_quick_open") as search:
                    app.submit_overview_search()
                search.assert_called_once_with(initial_query="gibt es nicht")
        # Jede Ansicht merkt sich ihre eigene Suche, wie Startseite und Vorlagen.
        app.set_home_view()
        self.idle()
        self.assertEqual(app.overview_search_var.get(), "")
        app.set_pages_view()
        self.idle()
        self.assertEqual(app.overview_search_var.get(), "gibt es nicht")

    def test_overviews_stay_reachable_in_small_windows(self):
        app = self.app
        for width, font in ((860, "mittel"), (740, "gross")):
            self.small_screen(width, 480)
            self.size(width, 480, font)
            self.assertEqual((self.root.winfo_width(), self.root.winfo_height()), (width, 480))
            for name, (show, _other) in self.views.items():
                with self.subTest(view=name, width=width):
                    show()
                    self.idle()
                    self.assertGreaterEqual(app.overview_search_entry.winfo_width(), 100)
                    self.assertGreaterEqual(app.home_canvas.winfo_height(), 100)
                    app.home_canvas.yview_moveto(1)
                    self.idle()
                    last = self.rows()[-1]
                    bottom = app.home_canvas.winfo_rooty() + app.home_canvas.winfo_height()
                    self.assertLessEqual(last.winfo_rooty() + last.winfo_height(), bottom)

    # E: Aktionen bei wenig Höhe und wenig Breite
    def assert_inside_window(self, widget):
        self.assertTrue(widget.winfo_ismapped(), getattr(widget, "text", widget))
        for start, length, limit in (
                (widget.winfo_rootx() - self.root.winfo_rootx(), widget.winfo_width(), self.root.winfo_width()),
                (widget.winfo_rooty() - self.root.winfo_rooty(), widget.winfo_height(), self.root.winfo_height())):
            self.assertGreaterEqual(start, 0)
            self.assertGreaterEqual(length, 24)
            self.assertLessEqual(start + length, limit)

    def footer_buttons(self):
        return [widget for widget in descendants(self.app.template_actions) if isinstance(widget, self.mod.RoundedButton)]

    def test_page_actions_stay_reachable_in_low_windows(self):
        app = self.app
        app.open_calendar_view()
        self.idle()
        everything = {spec[0] for spec in app.calendar_footer_actions()}
        self.assertEqual(len(self.footer_buttons()), len(everything))
        for width in (860, 740):
            self.small_screen(width, 460)
            # Die offene Ansicht folgt der Höhe, ohne neu geöffnet zu werden.
            self.size(width, 460)
            for name, show in (("calendar", app.open_calendar_view), ("library", app.set_library_view),
                               ("templates", app.set_template_view), ("review", app.calendar_open_week_review)):
                with self.subTest(view=name, width=width):
                    show()
                    self.idle()
                    buttons = self.footer_buttons()
                    self.assertTrue(buttons)
                    for button in buttons:
                        self.assert_inside_window(button)
                    self.assertGreaterEqual(app.home_canvas.winfo_height(), 80)
        app.open_calendar_view()
        self.idle()
        buttons = self.footer_buttons()
        with patch.object(app, "_popup_at_widget") as popup:
            buttons[-1].command()
        menu = popup.call_args.args[0]
        reachable = {button.text for button in buttons[:-1]} | {
            menu.entrycget(index, "label") for index in range(menu.index("end") + 1)}
        self.assertEqual(reachable, everything)
        self.assertEqual(menu.index("end") + 1, len(everything) - len(buttons) + 1)

    def test_page_actions_follow_the_height(self):
        app = self.app
        app.open_calendar_view()
        self.idle()
        self.small_screen(860, 460)
        self.size(860, 460)
        self.assertEqual(len(self.footer_buttons()), 3)
        self.size(860, 860)
        self.assertEqual(len(self.footer_buttons()), 5)
        # Gegenprobe Mac: Tk nennt beim Umbau noch die Höhe von vorher.
        for height, stale, count in ((460, 860, 3), (860, 460, 5)):
            with self.subTest(height=height), patch.object(self.root, "winfo_height", return_value=stale):
                self.size(860, height)
                self.assertEqual(len(self.footer_buttons()), count)

    def test_more_button_opens_every_moved_action(self):
        app = self.app
        self.small_screen(860, 460)
        self.size(860, 460)
        for name, show in (("calendar", app.open_calendar_view), ("week", app.calendar_open_week_review),
                           ("library", app.set_library_view)):
            with self.subTest(view=name), patch.object(tk.Menu, "tk_popup") as popup:
                show()
                self.idle()
                more = self.footer_buttons()[-1]
                self.assertTrue(more.text.startswith("Mehr"))
                more.command()
                popup.assert_called_once()
                self.assertEqual(app.menus[-1].index("end") + 1, len(app._page_more_specs))

    def test_search_and_view_change_after_scrolling_show_content(self):
        app = self.app
        for number in range(60):
            app.lists.append(app.new_list_object(f"Rollprobe {number}", list_kind="note"))
        self.size(1000, 700)

        def assert_filled():
            self.assertLessEqual(app.home_canvas.canvasy(0), max(0, app.home_content.winfo_reqheight() - 100))
            self.assertEqual(app.home_content.winfo_rooty(), app.home_canvas.winfo_rooty())
        for query in ("rollprobe 5", "gibt es nicht", ""):
            with self.subTest(query=query):
                app.overview_search_var.set("")
                app.set_notes_view()
                self.idle()
                app.home_canvas.yview_moveto(1)
                self.idle()
                self.assertGreater(app.home_canvas.canvasy(0), 500)
                app.overview_search_var.set(query or "rollprobe")
                self.idle()
                assert_filled()
        for name, show in (("pages", app.set_pages_view), ("drawings", app.set_drawings_view),
                           ("library", app.set_library_view), ("templates", app.set_template_view),
                           ("history", lambda: app._activate_system_view(app.HISTORY_VIEW)), ("home", app.set_home_view)):
            with self.subTest(view=name):
                app.set_notes_view()
                self.idle()
                app.home_canvas.yview_moveto(1)
                self.idle()
                show()
                self.idle()
                assert_filled()

    def test_overdue_hint_keeps_its_actions(self):
        app = self.app
        self.small_screen(740, 460)
        for width in (1360, 860, 740):
            with self.subTest(width=width):
                self.size(width, 700)
                app.set_overdue_view()
                self.idle()
                for button in (app.overdue_plan_button, app.overdue_shift_button):
                    self.assert_inside_window(button)
                    self.assertGreaterEqual(button.winfo_width(), int(button.cget("width")))
                self.assertGreaterEqual(app.overdue_banner_text.winfo_width(), 200)

    def test_quick_search_stays_inside_low_windows(self):
        app = self.app
        self.small_screen(860, 460)
        self.size(860, 460)
        app.show_quick_open(initial_query="reise")
        self.idle()
        state = app._quick_open
        self.assert_inside_window(state["stage"])
        self.assert_inside_window(state["tree"])
        font = self.mod.ui_font_object(root=self.root, font=self.mod.app_font(11))
        paths = [str(state["tree"].item(row, "values")[0]) for row in state["tree"].get_children()]
        self.assertTrue(any("Vorbereitung" in path for path in paths), paths)
        self.assertLessEqual(max(map(font.measure, paths)), int(state["tree"].column("path", "width")))
        app.close_quick_open()

    def test_week_review_keeps_every_column(self):
        app = self.app
        self.small_screen(740, 460)
        for width in (740, 1360):
            with self.subTest(width=width):
                self.size(width, 700)
                app.open_calendar_view()
                self.idle()
                app.calendar_open_week_review()
                self.idle()
                done = next(widget for widget in descendants(app.home_content) if isinstance(widget, tk.Label)
                            and widget.cget("text") == "Erledigt")
                self.assertGreaterEqual(done.winfo_width(), done.winfo_reqwidth())
                self.assertLessEqual(done.winfo_x() + done.winfo_width(), done.master.winfo_width())
                self.assert_inside_window(app.home_canvas)

    # H1 bis H3
    def test_headings_and_empty_states_share_one_axis(self):
        app = self.app

        def text_left(widget):
            return self.left(widget) + sum(int(str(widget.cget(option))) for option in ("padx", "bd", "highlightthickness"))

        def first_text(area):
            return next(text_left(widget) for widget in descendants(area) if isinstance(widget, tk.Label)
                        and widget.winfo_ismapped() and str(widget.cget("text")).strip()
                        and str(widget.cget("anchor")) in ("w", "nw"))
        app.set_home_view()
        self.idle()
        axis = first_text(app.home_content)
        for name, show in (("notes", app.set_notes_view), ("pages", app.set_pages_view),
                           ("drawings", app.set_drawings_view), ("calendar", app.open_calendar_view)):
            with self.subTest(view=name):
                show()
                self.idle()
                self.assertEqual(first_text(app.home_content), axis)
        app.set_overdue_view()
        self.idle()
        self.assertEqual(text_left(app.overdue_banner_text), axis)

    def test_library_search_filters_lists_and_folders(self):
        app = self.app
        app.set_library_view()
        self.idle()
        app.overview_search_var.set("zwischenhalten")
        self.idle()
        texts = " ".join(str(widget.cget("text")) for widget in descendants(app.home_content) if isinstance(widget, tk.Label))
        self.assertIn("Reiseplan mit Zwischenhalten", texts)
        self.assertNotIn("Fotobuch", texts)
        app.overview_search_var.set("gibt es nicht")
        self.idle()
        texts = " ".join(str(widget.cget("text")) for widget in descendants(app.home_content) if isinstance(widget, tk.Label))
        self.assertIn("Keine Treffer", texts)

    def test_find_shortcut_reaches_the_field(self):
        for name, (show, _other) in self.views.items():
            with self.subTest(view=name), patch.object(self.app.overview_search_entry, "focus_set") as focus:
                show()
                self.idle()
                self.assertEqual(self.app.focus_search(), "break")
                focus.assert_called_once_with()

    # H7
    def _calendar_heading_label(self, expected_text):
        matches = [
            widget for widget in descendants(self.app.home_content)
            if isinstance(widget, tk.Label) and str(widget.cget("text")) == expected_text
        ]
        self.assertEqual(len(matches), 1, f"Erwartete eindeutige Überschrift {expected_text!r}, gefunden: {len(matches)}")
        return matches[0]

    def _assert_calendar_and_review_axis(self):
        app = self.app
        app.open_calendar_view()
        self.idle()

        def text_left(widget):
            return self.left(widget) + int(widget.cget("padx")) + int(widget.cget("bd"))

        anchor = getattr(app, "_calendar_anchor", date.today())
        week = app.week_days(reference=anchor)
        expected_calendar_title = f"{week[0]:%d.%m.}–{week[-1]:%d.%m.%Y}"
        title = self._calendar_heading_label(expected_calendar_title)
        calendar = text_left(title)
        self.assertEqual(title.cget("bg"), app.theme["card"])
        buttons = [widget for widget in descendants(app.home_content) if isinstance(widget, self.mod.RoundedButton)]
        self.assertEqual(buttons[0].cget("bg"), app.theme["card"])
        for cell in app._calendar_day_cells.values():
            for label in cell.winfo_children():
                if isinstance(label, tk.Label) and label.winfo_manager() == "pack":
                    self.assertGreaterEqual(text_left(label) - self.left(cell), 8)
        app.calendar_open_week_review()
        self.idle()
        days = app.week_review_data(getattr(app, "_week_offset", 0))["days"]
        first, last = date.fromisoformat(days[0]), date.fromisoformat(days[-1])
        expected_review_title = self.mod.glide_i18n.t(
            "ui.render_week_review.week_from_to",
            "Woche vom {first} bis {last}",
            first=f"{first:%d.%m.}",
            last=f"{last:%d.%m.%Y}",
        )
        self.assertEqual(calendar, text_left(self._calendar_heading_label(expected_review_title)))

    def test_calendar_heading_shares_the_review_axis(self):
        self._assert_calendar_and_review_axis()

    def test_calendar_heading_year_boundary_shares_the_review_axis(self):
        app = self.app
        previous_anchor = getattr(app, "_calendar_anchor", date.today())
        previous_mode = getattr(app, "_calendar_mode", "week")
        try:
            app._calendar_anchor = date(2026, 12, 28)
            app._calendar_mode = "week"
            week = app.week_days(reference=date(2026, 12, 28))
            self.assertNotEqual(week[0].year, week[-1].year)
            self._assert_calendar_and_review_axis()
        finally:
            app._calendar_anchor = previous_anchor
            app._calendar_mode = previous_mode

    # H8
    def test_notebook_search_fits_its_placeholder(self):
        app = self.app
        largest = list(app.UI_FONT_SIZE_CHOICES)[-1]
        for width in (1360, 1280, 1240, 1200, 1160, 1040, 860):
            for font in ("mittel", largest) if width in (1360, 1200, 860) else ("mittel",):
                with self.subTest(width=width, font=font):
                    self.size(width, 860, font)
                    app.set_active_folder(self.book)
                    self.idle()
                    self.assertTrue(app.journal_filter_button.winfo_ismapped())
                    field = self.mod.ui_font_object(root=self.root, font=app.search_entry.cget("font"))
                    needed = field.measure(app.search_placeholder_text)
                    self.assertGreaterEqual(app.search_entry.winfo_width(), needed)

    def test_period_label_depends_on_the_width_only(self):
        app = self.app
        app.set_active_folder(self.book)
        button, seen = app.journal_filter_button, {}
        for width in (1600, 1440, 1360, 1280, 1200, 1040, 960, 860, 960, 1040, 1200, 1280, 1360, 1440, 1600):
            self.size(width, 860)
            for route in ("dragged", "opened"):
                with self.subTest(width=width, route=route):
                    if route == "opened":
                        app.set_table_view()
                        app.set_active_folder(self.book)
                        self.idle()
                    self.assertEqual(button.text, seen.setdefault(width, button.text))
        self.assertEqual(seen[1600], button._accessible_name)
        self.assertTrue({seen[1040], seen[960]} - {button._accessible_name}, seen)

    def test_search_stays_readable_while_the_window_shrinks(self):
        app = self.app
        largest = list(app.UI_FONT_SIZE_CHOICES)[-1]
        original = self.mod.ui_font_object
        app.set_active_list(app.lists[-1]["id"])
        self.size(1220, 860, largest)
        menu = getattr(app, "custom_menubar", None)
        title = (app.header_frame.winfo_width() - app.packed_width(app.header_controls) - 12
                 - (app.packed_width(menu) + 8 if menu is not None else 0))

        def wide_title(*args, **options):
            """Titel wie unter Windows bei sehr großer Schrift: Die Kopfknöpfe rücken schon unter 1220 px herunter.
            Aus der Kopfbreite berechnet, damit die Schwelle auf jeder Plattform im Messbereich liegt."""
            font = original(*args, **options)
            if str(options.get("font")) == str(app.title_label.cget("font")):
                return SimpleNamespace(measure=lambda _text: title)
            return font
        docked = set()
        with patch.object(self.mod, "ui_font_object", wide_title):
            for name, show in (("list", lambda: app.set_active_list(app.lists[-1]["id"])), ("table", app.set_table_view),
                               ("notebook", lambda: app.set_active_folder(self.book))):
                self.size(1280, 860, largest)
                show()
                self.idle()
                for width in [*range(1270, 1140, -10), *range(1150, 1290, 10)]:
                    with self.subTest(view=name, width=width):
                        self.size(width, 860)
                        docked.add((app._header_actions_docked, app.content_toolbar.winfo_width() >= 850))
                        field = original(root=self.root, font=app.search_entry.cget("font"))
                        self.assertGreaterEqual(app.search_entry.winfo_width(), field.measure(app.search_placeholder_text))
        self.assertIn((True, True), docked)
        self.assertIn((False, True), docked)

    def test_toolbar_rows_depend_only_on_the_width(self):
        """Ein Sprung wie beim Maximieren führt zur selben Aufteilung wie das Öffnen in dieser Größe."""
        app = self.app
        views = {"list": lambda: app.set_active_list(app.lists[-1]["id"]), "table": app.set_table_view,
                 "notebook": lambda: app.set_active_folder(self.book)}
        for font in ("mittel", list(app.UI_FONT_SIZE_CHOICES)[-1]):
            for name, show in views.items():
                expected = {}
                for width in (1000, 1280, 1360):
                    self.size(width, 860, font)
                    app.set_notes_view()
                    self.idle()
                    show()
                    self.idle()
                    expected[width] = app.content_toolbar.winfo_height()
                for start, width in ((860, 1280), (1000, 1280), (1000, 1360), (1360, 1000), (1600, 1280)):
                    with self.subTest(view=name, font=font, start=start, width=width):
                        self.size(start, 860)
                        self.size(width, 860)
                        self.assertEqual(app.content_toolbar.winfo_height(), expected[width])

    def test_two_toolbar_rows_have_one_height(self):
        app = self.app
        app.set_active_list(app.lists[-1]["id"])
        for width in (1160, 860):
            heights = set()
            for start in ((1360,), (1160, 860), (1280, 860), (1000,), (860, 1160)):
                for step in (*start, width):
                    self.size(step, 860)
                heights.add(app.content_toolbar.winfo_height())
            with self.subTest(width=width):
                self.assertEqual(len(heights), 1, heights)

    def test_header_height_follows_the_font_size(self):
        app = self.app
        app.set_active_list(app.lists[-1]["id"])

        def choose(font):
            """Ablauf der Einstellungen nach „Speichern“."""
            app.settings["ui_font_size"] = font
            app._ui_font_family = None
            app.apply_ui_font()
            app.apply_theme()
            app.update_header_title()
            app.refresh_tree()
            self.idle()
            return app.header_card.winfo_height()
        for width in (860, 1000, 1280):
            with self.subTest(width=width):
                self.size(width, 860)
                for font in (list(app.UI_FONT_SIZE_CHOICES)[-1], "mittel"):
                    height = choose(font)
                    app._header_height_key = None
                    app.schedule_fixed_layout_sync()
                    self.idle()
                    self.assertEqual(height, app.header_card.winfo_height())

    def test_moved_header_buttons_arrange_the_toolbar_again(self):
        """Meldet Tk die Kopfbreite zuletzt, war die Leiste noch mit den Knöpfen darin aufgeteilt."""
        app = self.app
        app.set_active_list(app.lists[-1]["id"])
        self.size(1280, 860)
        height = app.content_toolbar.winfo_height()
        with patch.object(self.mod, "ui_font_object", lambda *_args, **_options: SimpleNamespace(measure=lambda _text: 1200)):
            app.sync_tool_band()
            self.idle()
            self.assertTrue(app._header_actions_docked)
        self.assertGreater(app.content_toolbar.winfo_height(), height)
        app.sync_header_action_host()
        self.idle()
        self.assertEqual(app.content_toolbar.winfo_height(), height)

    def test_table_and_list_search_fit_their_placeholder(self):
        app = self.app
        for width in (1280, 1240, 1200, 1160):
            for name, show in (("list", lambda: app.set_active_list(app.lists[-1]["id"])), ("table", app.set_table_view)):
                with self.subTest(width=width, view=name):
                    self.size(width, 860)
                    show()
                    self.idle()
                    field = self.mod.ui_font_object(root=self.root, font=app.search_entry.cget("font"))
                    self.assertGreaterEqual(app.search_entry.winfo_width(), field.measure(app.search_placeholder_text))

    def test_header_and_content_outer_alignment_and_scrollbar_bounds(self):
        app = self.app
        self.size(1280, 840)
        for show in (app.set_home_view, app.set_today_view, lambda: app.set_active_list(app.lists[-1]["id"])):
            show()
            self.idle()
            hx1 = app.header_card.winfo_rootx()
            hx2 = hx1 + app.header_card.winfo_width()
            self.assertEqual(app.sidebar_shell.winfo_rootx(), hx1)
            self.assertEqual(app.sidebar_shell.winfo_rooty(), app.content_frame.winfo_rooty())
            self.assertEqual(app.content_frame.winfo_rootx(),
                             hx1 + app.sidebar_shell.winfo_width() + app.HOME_CARD_GAP)
            if app.view_mode == app.HOME_VIEW:
                children = [w for w in app.home_content.winfo_children() if w.winfo_ismapped()]
                self.assertEqual(min(w.winfo_rootx() for w in children), app.content_frame.winfo_rootx())
                self.assertEqual(max(w.winfo_rootx() + w.winfo_width() for w in children), hx2)
                if app.home_scrollbar.winfo_ismapped():
                    self.assertLessEqual(app.home_scrollbar.winfo_rootx() + app.home_scrollbar.winfo_width(),
                                         self.root.winfo_rootx() + self.root.winfo_width())
            else:
                self.assertEqual(app.list_frame_outer.winfo_rootx(), app.content_frame.winfo_rootx())
                self.assertEqual(app.list_frame_outer.winfo_rootx() + app.list_frame_outer.winfo_width(), hx2)


if __name__ == "__main__":
    unittest.main()
