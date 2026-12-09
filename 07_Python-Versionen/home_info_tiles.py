# SPDX-License-Identifier: MPL-2.0
"""Info-Kacheln der Startseite (Projekte, Woche, Schnellerfassung, Wissen, KI, Impuls).

WA-39-Pilot (Prototyp 05.12.2026) nach dem Muster von `home_task_tiles`: kein
Zugriff auf ListApp, Tk oder persistente Daten. Der Host liefert Anzeigedaten,
die UI-Bausteine (`TileUI`) und die vorhandenen Aktionen (`InfoCommands`).
Callbacks halten nur IDs und die jeweilige vorhandene Aktion.
"""
from dataclasses import dataclass
from datetime import date
from typing import Callable

import i18n as glide_i18n
import project_dashboard as glide_project_dashboard
from home_task_tiles import dashboard_date, day_workload


@dataclass(frozen=True, slots=True)
class InfoCommands:
    open_project: Callable
    project_overview: Callable
    quick_capture: Callable
    new_list: Callable
    pages: Callable
    notes: Callable
    documents: Callable
    prompts: Callable
    contexts: Callable


def _rate(value):
    text = f"{value:g}"
    return text.replace(".", ",") if glide_i18n.get_language() == "de" else text


def project_details(project):
    """Statuszeile einer Projektzeile; Tk-frei und einzeln prüfbar."""
    open_count = int(project.get("open") or 0)
    done_count = int(project.get("done") or 0)
    total_count = done_count + open_count
    details = [glide_i18n.t("home.projects.status", "{open} offen · {overdue} überfällig · {rate} % erledigt",
                            open=open_count, overdue=project["overdue"], rate=_rate(project["completion_rate"]))]
    if total_count > 0:
        details.append(glide_i18n.t("home.projects.progress", "{done}/{total} erledigt",
                                    done=done_count, total=total_count))
    if project["next_due"]:
        details.append(glide_i18n.t("home.projects.due", "Nächste Frist: {date}",
                                    date=dashboard_date(date.fromisoformat(project["next_due"]))))
    if project.get("next_action"):
        details.append(glide_i18n.t("home.projects.next_action", "Als Nächstes: {title}",
                                    title=project["next_action"]["title"]))
    knowledge_count = int(project.get("knowledge_count") or 0)
    if knowledge_count == 1:
        details.append(glide_i18n.t("home.projects.knowledge_one", "{count} Wissensdokument",
                                    count=knowledge_count))
    elif knowledge_count > 1:
        details.append(glide_i18n.t("home.projects.knowledge", "{count} Wissensdokumente",
                                    count=knowledge_count))
    return " · ".join(details)


@dataclass(slots=True)
class HomeInfoTiles:
    ui: object
    commands: InfoCommands
    project_progress: Callable | None = None

    def render_projects(self, parent, project_data):
        ui, cmd = self.ui, self.commands
        tile = ui.card(parent, glide_i18n.t("home.projects.title", "Aktive Projekte"))
        total, projects = glide_project_dashboard.active_preview(project_data["projects"])
        if not projects:
            ui.label(tile, glide_i18n.t("home.projects.empty", "In Projektordnern sind keine Aufgaben offen."),
                     color="muted")
        open_project = cmd.open_project
        for project in projects:
            ui.action(tile, project["title"], lambda pid=project["id"]: open_project(pid), "ui_accent")
            ui.label(tile, project_details(project), size=10, color="muted")
            if self.project_progress is not None:
                self.project_progress(tile, project["done"], project["done"] + project["open"])
        if total > len(projects):
            ui.label(tile, glide_i18n.t("home.projects.remaining", "Weitere aktive Projekte: {count}",
                                        count=total - len(projects)), size=10, color="muted")
        ui.action(tile, glide_i18n.t("ui.project_dashboard.title", "Projektübersicht"),
                  cmd.project_overview, "accent" if not projects else "muted")

    def render_week(self, parent, days, weekdays, open_calendar, open_day):
        ui = self.ui
        tile = ui.card(parent, glide_i18n.t("ui.kachel_week.the_next_seven_days", "Die nächsten sieben Tage"))
        planned = sum(summary["items"] for _day, _due, summary, _done in days)
        empty = not (planned or any(due for _day, due, _summary, _done in days))
        if empty:
            ui.label(tile, glide_i18n.t("home.week.empty_plan", "Keine geplanten oder fälligen Aufgaben."),
                     color="muted")
            ui.action(tile, glide_i18n.t("home.start.today", "Heute planen"), open_day, "accent")
        ui.action(tile, glide_i18n.t("home.week.calendar", "Kalender öffnen"), open_calendar,
                  "muted" if empty else "accent")
        if empty:
            return
        if planned:
            done = sum(done for _day, _due, _summary, done in days)
            ui.label(tile, glide_i18n.t("home.week.planned_progress", "{done} von {total} eingeplanten Aufgaben erledigt",
                                       done=done, total=planned), color="muted")
            if self.project_progress is not None:
                self.project_progress(tile, done, planned)
        for day, due, summary, _done in days:
            current = date.fromisoformat(day)
            date_label = f"{weekdays[current.weekday()]} · {dashboard_date(current)}"
            ui.label(tile, date_label, 10, True)
            deadlines = glide_i18n.t("home.week.due_count", "Offene Fälligkeiten: {count}", count=due)
            ui.label(tile, f"{deadlines} · {day_workload(summary)}", color="muted")
            if self.project_progress is not None and summary["remaining"] is not None and summary["capacity"] and summary["minutes"]:
                label = glide_i18n.t("home.week.booked_capacity", "Kapazität belegt")
                self.project_progress(tile, summary["minutes"], summary["capacity"], label=label)

    def render_capture(self, parent, read_only):
        ui, cmd = self.ui, self.commands
        tile = ui.card(parent, glide_i18n.t("ui.show_quick_capture.quick_capture", "Schnellerfassung"))
        if read_only:
            ui.label(tile, glide_i18n.t("home.capture.read_only", "Das Profil ist schreibgeschützt."), color="muted")
            return
        ui.action(tile, glide_i18n.t("home.capture.task", "Aufgabe erfassen"), cmd.quick_capture, "accent")
        ui.action(tile, glide_i18n.t("menu.file.new_list", "Neue Liste"), cmd.new_list, "muted")

    def render_knowledge(self, parent, knowledge):
        ui, cmd = self.ui, self.commands
        tile = ui.card(parent, glide_i18n.t("home.knowledge.title", "Wissensbereiche"))
        ui.label(tile, glide_i18n.t("home.knowledge.status", "{pages} Seiten · {notes} Notizen · {documents} Dokumente",
                                    pages=knowledge["pages"], notes=knowledge["notes"],
                                    documents=knowledge["galleries"] + knowledge["drawings"]), size=10, color="muted")
        for caption, command in ((glide_i18n.t("home.knowledge.pages", "Seiten"), cmd.pages),
                                 (glide_i18n.t("home.knowledge.notes", "Notizen"), cmd.notes),
                                 (glide_i18n.t("home.knowledge.documents", "Dokumentenbibliothek"), cmd.documents)):
            ui.action(tile, caption, command, "muted")

    def render_ai(self, parent):
        ui, cmd = self.ui, self.commands
        tile = ui.card(parent, glide_i18n.t("home.ai.title", "KI-Arbeitsbereich"))
        ui.action(tile, glide_i18n.t("home.ai.prompts", "Prompt-Bibliothek"), cmd.prompts, "muted")
        ui.action(tile, glide_i18n.t("home.ai.contexts", "Kontextbibliothek"), cmd.contexts, "muted")

    def render_impulse(self, parent, text, spacing):
        tile = self.ui.card(parent, glide_i18n.t("ui.kachel_impulse.thought_for_the_day", "Impuls für den Tag"))
        self.ui.label(tile, text, 11, color="text", pady=(spacing, spacing))
