# SPDX-License-Identifier: MPL-2.0
"""Heute-/Nächste-Aufgabe-Kacheln über explizite Daten und UI-Operationen.

Kein Zugriff auf ListApp, Tk oder persistente Daten. Der Host liefert die
bestehenden Karten-/Text-/Aktionsbausteine und verwaltet ihre Lebensdauer.
Callbacks halten nur IDs und die jeweilige vorhandene Aktion.
"""
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Callable
import day_relief
import i18n as glide_i18n
import planning


@dataclass(frozen=True, slots=True)
class TaskLink:
    title: str
    list_id: str
    item_id: str
    color: str
    selected: bool = False


@dataclass(frozen=True, slots=True)
class TodayContent:
    planned_total: int
    open_total: int
    planning: str
    tasks: tuple
    next_task: TaskLink | None
    show_goal: bool
    inbox_total: int
    due_lists: tuple
    writable: bool
    selecting: bool = False
    selected_total: int = 0
    available_total: int = 0
    page: int = 0
    pages: int = 1
    day_title: str = 'Heute'
    is_today: bool = True
    due_total: int | None = None
    overdue_total: int = 0
    compact_preview: bool = False


@dataclass(frozen=True, slots=True)
class FocusContent:
    task: TaskLink | None
    details: str = ''
    writable: bool = True
    # Diese Aufgabe läuft bereits im Fokus: „Fokus anzeigen“ statt eines zweiten Starts.
    focused: bool = False


@dataclass(frozen=True, slots=True)
class TileUI:
    card: Callable
    label: Callable
    action: Callable
    flow: Callable
    goal: Callable
    task_row: Callable


@dataclass(frozen=True, slots=True)
class TileCommands:
    open_task: Callable
    complete: Callable
    open_list: Callable
    today: Callable
    upcoming: Callable
    next_task: Callable
    focus: Callable | None = None
    plan: Callable | None = None
    proposal: Callable | None = None
    selection_start: Callable | None = None
    selection_toggle: Callable | None = None
    selection_all: Callable | None = None
    selection_clear: Callable | None = None
    selection_plan: Callable | None = None
    selection_end: Callable | None = None
    selection_page: Callable | None = None
    selection_edit: Callable | None = None
    day_shift: Callable | None = None
    day_choose: Callable | None = None
    day_today: Callable | None = None
    day_open: Callable | None = None
    day_week: Callable | None = None
    overdue: Callable | None = None


def planned_effort(summary):
    if summary["items"] and not summary["estimated"]:
        return glide_i18n.t("home.plan.no_effort_estimates", "Aufwand noch ohne Schätzung")
    return glide_i18n.t("home.plan.effort", "Geschätzter Aufwand: {duration}",
                        duration=planning.duration(summary["minutes"]))


def day_workload(summary):
    lines = [planned_effort(summary)]
    if summary["remaining"] is not None:
        lines.append(glide_i18n.t("home.plan.capacity", "Verfügbare Kapazität: {duration}",
                                  duration=planning.duration(summary["capacity"])))
    lines.append(day_relief.available_text(summary))
    return "\n".join(lines)


def shift_day(value, step):
    """Begrenzte Datumsnavigation; Kalendergrenzen ändern den Tag nicht."""
    current = date.fromisoformat(value)
    try:
        return (current + timedelta(days=step)).isoformat()
    except OverflowError:
        return value


def dashboard_date(day):
    """Datum der Startseitenvorschauen in der gewählten Oberflächensprache."""
    pattern = "%m/%d/%Y" if glide_i18n.get_language() == "en" else "%d.%m.%Y"
    return day.strftime(pattern)


def day_title(value, today):
    current = date.fromisoformat(value)
    if current == today:
        return glide_i18n.t("menu.view.today", 'Heute')
    offset = (current - today).days
    prefix = {-1: glide_i18n.t("mod.home_task_tiles.day_title.yesterday", 'Gestern'), 1: glide_i18n.t("calendar.tomorrow", 'Morgen')}.get(offset, current.strftime('%d.%m.%Y'))
    return prefix + (' · ' + current.strftime('%d.%m.%Y') if offset in (-1, 1) else '')


def week_choices(value, offset=0):
    """Kalenderwoche um den betrachteten Tag; auch die Datumsextreme bleiben gültig."""
    current = date.fromisoformat(value)
    monday = current.toordinal() - current.weekday() + 7 * offset
    names = ('Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So')
    result = []
    for index in range(7):
        ordinal = monday + index
        if date.min.toordinal() <= ordinal <= date.max.toordinal():
            day = date.fromordinal(ordinal)
            result.append((day.isoformat(), f'{names[index]} · {day:%d.%m.%Y}'))
    return tuple(result)


def planning_selection(entries, selected=(), page=0, page_size=10):
    """Offene Tageszeilen und stabile Auswahl über Seiten, ohne Mutation.

    Der Aufrufer liefert den aktuellen Tag ohne Archivlisten. Die Projektion
    verwirft inzwischen erledigte/fehlende IDs und zählt jede ID einmal.
    """
    rows, seen = [], set()
    for entry in entries:
        item = entry[-1]
        identity = item.get('id')
        if not isinstance(identity, str) or not identity or identity in seen or item.get('done'):
            continue
        seen.add(identity)
        rows.append(entry)
    available = tuple(entry[-1]['id'] for entry in rows)
    selected = set(selected)
    chosen = tuple(identity for identity in available if identity in selected)
    page_size = max(1, page_size)
    pages = max(1, (len(rows) + page_size - 1) // page_size)
    page = max(0, min(page, pages - 1))
    return dict(rows=tuple(rows[page * page_size:(page + 1) * page_size]),
                available=available, selected=chosen, page=page, pages=pages)


@dataclass(frozen=True, slots=True)
class HomeTaskTiles:
    ui: TileUI
    commands: TileCommands
    icons: dict
    spacing: tuple

    def open_link(self, parent, task):
        # Keine Callbackbindung an diese kurzlebige Rendererinstanz: Die
        # Retention kann die eigentlichen Aktionen anhand Funktion/IDs abgleichen.
        open_task = self.commands.open_task
        return self.ui.action(parent, task.title,
                              lambda lid=task.list_id, iid=task.item_id: open_task(lid, iid), task.color)

    def render_today(self, parent, content):
        ui = self.ui
        tile = ui.card(parent, f"{self.icons['today']}  {content.day_title}")
        if self.commands.day_shift is not None:
            row = ui.flow(tile, pady=(self.spacing[0], self.spacing[4]))
            turn = self.commands.day_shift
            ui.action(row, glide_i18n.t("mod.home_task_tiles.render_today.previous_day", 'Voriger Tag'), lambda: turn(-1), 'muted', side='left')
            ui.action(row, glide_i18n.t("ui.home_batch.date", "Datum …"), self.commands.day_choose, 'muted', side='left')
            if self.commands.day_week is not None:
                ui.action(row, glide_i18n.t("mod.home_task_tiles.render_today.week", 'Woche …'), self.commands.day_week, 'muted', side='left')
            ui.action(row, glide_i18n.t("mod.home_task_tiles.render_today.next_day", 'Nächster Tag'), lambda: turn(1), 'muted', side='left')
            if not content.is_today:
                ui.action(row, glide_i18n.t("menu.view.today", 'Heute'), self.commands.day_today, 'muted', side='left')
        if content.show_goal:
            ui.goal(tile)
        if content.next_task is not None:
            ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_today.next", 'Als Nächstes'), 10, True, 'muted', pady=(self.spacing[0], self.spacing[3]))
            if content.compact_preview:
                task = content.next_task
                open_task, complete = self.commands.open_task, self.commands.complete
                ui.task_row(tile, task,
                            lambda lid=task.list_id, iid=task.item_id: open_task(lid, iid),
                            (lambda iid=task.item_id: complete(iid)) if content.writable else None)
            else:
                self.open_link(tile, content.next_task)
        ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_today.planned", 'Eingeplant'), 10, True, 'muted',
                 pady=(self.spacing[10] if content.next_task else self.spacing[0], self.spacing[3]))
        self.render_planned(tile, content)
        ui.label(tile, glide_i18n.t("ui.refresh_task_overview.due_today", 'Heute fällig') if content.is_today else glide_i18n.t("ui.refresh_task_overview.due_on_this_day", 'An diesem Tag fällig'), 10, True, 'muted',
                 pady=(self.spacing[10], self.spacing[3]))
        if content.due_total and (content.compact_preview or len(content.due_lists) > 1):
            ui.label(tile, glide_i18n.t("home.today.due_open", "{count} offen",
                                       count=content.due_total), color="muted")
        if content.due_lists or not content.due_total:
            self.render_due(tile, content.due_lists, content.is_today)
        if content.is_today and content.overdue_total and self.commands.overdue is not None:
            ui.action(tile, glide_i18n.t("home.today.overdue", "Überfällig: {count}",
                                         count=content.overdue_total), self.commands.overdue, "due_action")
        controls = ui.flow(tile, pady=(self.spacing[4], self.spacing[0])) if content.compact_preview else tile
        ui.action(controls, f"{self.icons['today']}  " + (glide_i18n.t("ui.show_daily_hints.open_today", 'Heute öffnen') if content.is_today else glide_i18n.t("mod.home_task_tiles.render_today.open_day_plan", 'Tagesplan öffnen')),
                  self.commands.day_open or self.commands.today, 'accent')
        if content.is_today and content.writable and self.commands.proposal is not None:
            ui.action(controls, glide_i18n.t("ui.render_day_proposal.what_fits_today", 'Was passt heute?'), self.commands.proposal, 'muted')
        return tile

    def render_planned(self, tile, content):
        ui = self.ui
        if content.planned_total or content.selecting:
            ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_planned.planned_open", '{planned_total} eingeplant · {open_total} offen{wert}', planned_total=content.planned_total, open_total=content.open_total, wert=f'\n{content.planning}' if content.planning else ''), color='muted')
            if content.tasks and not content.writable:
                ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_planned.read_only_tasks_can", 'Schreibgeschützt · Aufgaben lassen sich öffnen.'), color='muted')
            if content.selecting:
                ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_planned.selection_mode_boxes_select", 'Auswahlmodus · Kästchen wählen Aufgaben, ohne sie zu erledigen.'), color='muted')
                ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_planned.selected_open_tasks_for", '{selected_total} ausgewählt · {available_total} offene Tagesaufgaben', selected_total=content.selected_total, available_total=content.available_total),
                         color='muted')
                controls = ui.flow(tile, pady=(self.spacing[0], self.spacing[4]))
                for title, command in ((glide_i18n.t("ui.choose_cards.select_all", 'Alle auswählen'), self.commands.selection_all),
                                       (glide_i18n.t("drawing.action.clear_selection", 'Auswahl leeren'), self.commands.selection_clear),
                                       (glide_i18n.t("mod.home_task_tiles.render_planned.plan_selection", 'Auswahl planen …'), self.commands.selection_plan if content.selected_total else None),
                                       (glide_i18n.t("mod.home_task_tiles.render_planned.edit_selection", 'Auswahl bearbeiten …'), self.commands.selection_edit if content.selected_total else None),
                                       (glide_i18n.t("mod.home_task_tiles.render_planned.end_selection", 'Auswahl beenden'), self.commands.selection_end)):
                    if command is not None:
                        ui.action(controls, title, command, 'muted', side='left')
            open_task = self.commands.open_task
            complete = self.commands.selection_toggle if content.selecting else self.commands.complete
            for task in content.tasks:
                ui.task_row(tile, task,
                            lambda lid=task.list_id, iid=task.item_id: open_task(lid, iid),
                            (lambda iid=task.item_id: complete(iid)) if content.writable and complete else None)
            if content.selecting and content.pages > 1:
                ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_planned.page_of", 'Seite {wert} von {pages}', wert=content.page + 1, pages=content.pages), color='muted')
                controls = ui.flow(tile, pady=(self.spacing[0], self.spacing[4]))
                turn = self.commands.selection_page
                for title, step in ((glide_i18n.t("mod.home_task_tiles.render_planned.previous_page", 'Vorige Seite'), -1), (glide_i18n.t("mod.home_task_tiles.render_planned.next_page", 'Weitere Seite'), 1)):
                    if turn is not None:
                        ui.action(controls, title, lambda value=step: turn(value), 'muted', side='left')
            if content.writable and content.open_total and not content.selecting and self.commands.selection_start:
                ui.action(tile, glide_i18n.t("mod.home_task_tiles.render_planned.select_several", 'Mehrere auswählen …'), self.commands.selection_start, 'muted')
        else:
            ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_planned.nothing_is_planned_for", 'Für heute ist noch nichts eingeplant.') if content.is_today else
                     glide_i18n.t("mod.home_task_tiles.render_planned.nothing_is_planned_for_2", 'Für diesen Tag ist noch nichts eingeplant.'), color='muted')
            if content.planning:
                ui.label(tile, content.planning, color='muted')
        if content.inbox_total:
            ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_planned.task_s_are_in", '{inbox_total} Aufgabe(n) liegen ohne Tag im Eingang.', inbox_total=content.inbox_total), color='muted')

    def render_due(self, tile, due_lists, is_today=True):
        open_list = self.commands.open_list
        for title, identity, color in due_lists:
            self.ui.action(tile, title, lambda lid=identity: open_list(lid), color)
        if not due_lists:
            self.ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_due.no_open_tasks_are", 'Für heute sind keine offenen Aufgaben fällig.') if is_today else
                          glide_i18n.t("mod.home_task_tiles.render_due.no_open_tasks_are_2", 'Für diesen Tag sind keine offenen Aufgaben fällig.'), color='muted')

    def render_focus(self, parent, content):
        ui = self.ui
        tile = ui.card(parent, glide_i18n.t("ui.home_more_actions.next_task", '{next}  Nächste Aufgabe', next=self.icons['next']))
        task = content.task
        if task is None:
            ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_focus.nothing_is_on_a", 'Nichts steht an. Ein guter Moment, um zu planen oder Feierabend zu machen.'), color='muted')
            ui.action(tile, glide_i18n.t("ui.kachel_stats.open_upcoming", '{in_progress}  Demnächst öffnen', in_progress=self.icons['in_progress']), self.commands.upcoming, 'due_action')
            return tile
        ui.label(tile, task.title, 12, True)
        ui.label(tile, content.details, color='muted')
        if content.focused:
            ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_focus.currently_running_in_focus", 'Läuft gerade im Fokus.'), color='muted')
        if not content.writable:
            ui.label(tile, glide_i18n.t("mod.home_task_tiles.render_focus.read_only_tasks_can", 'Schreibgeschützt · Aufgaben lassen sich öffnen.'), color='muted')
        row = ui.flow(tile, pady=(self.spacing[4], self.spacing[0]))
        open_task, complete = self.commands.open_task, self.commands.complete
        ui.action(row, glide_i18n.t("saved_view.manager.open", 'Öffnen'), lambda lid=task.list_id, iid=task.item_id: open_task(lid, iid), task.color, side='left')
        if content.writable:
            ui.action(row, glide_i18n.t("mod.home_task_tiles.render_focus.done", '{check}  Erledigt', check=self.icons['check']), lambda iid=task.item_id: complete(iid), 'confirm', side='left')
            focus, plan = self.commands.focus, self.commands.plan
            if focus is not None:
                ui.action(row, glide_i18n.t("mod.home_task_tiles.render_focus.show_focus", 'Fokus anzeigen') if content.focused else glide_i18n.t("ui.build_home_task_menu.start_focus", 'Fokus starten'),
                          lambda iid=task.item_id: focus(iid), 'due_action', side='left')
            if plan is not None:
                ui.action(row, glide_i18n.t("mod.home_task_tiles.render_focus.schedule", 'Einplanen …'), lambda iid=task.item_id: plan(iid), 'muted', side='left')
        ui.action(row, glide_i18n.t("mod.home_task_tiles.render_focus.show_in_section", '{next}  Im Abschnitt zeigen', next=self.icons['next']), self.commands.next_task, 'due_action', side='left')
        return tile
