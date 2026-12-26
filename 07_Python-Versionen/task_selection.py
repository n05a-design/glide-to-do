# SPDX-License-Identifier: MPL-2.0
"""Auswahlleiste und gemeinsame Bearbeitungstage im Aufgabenbaum."""
import i18n
import planning


def regular_view(app):
    return app.view_mode in ("list", app.TABLE_VIEW) and not getattr(
        getattr(app, "workspace", None), "visible", False)


def visible_ids(tree, identities):
    """Filtert gelöschte, ausgefilterte und eingeklappte Zeilen in Auswahlreihenfolge."""
    result = []
    for identity in identities:
        if not tree.exists(identity):
            continue
        parent = tree.parent(identity)
        while parent and tree.item(parent, "open"):
            parent = tree.parent(parent)
        if not parent:
            result.append(identity)
    return result


def restore_selection(app, identities, focus):
    visible = visible_ids(app.tree, identities)
    if visible:
        app.tree.selection_set(visible)
        focus = focus if focus in visible else visible[-1]
        app.tree.focus(focus)
        app.see_unless_folded(focus)


def schedule_sync(app):
    """Bündelt gestaute <<TreeviewSelect>>-Ereignisse zu einem Abgleich der Auswahlleiste.

    Nach einer Sammelaktion meldet Tk je betroffener Zeile ein Ereignis; jeder
    Abgleich kostet O(Auswahl), ungebündelt wuchs die Wartezeit quadratisch.
    """
    if getattr(app, "_selection_bar_job", None) is not None:
        return

    def update():
        app._after_ids.discard(app._selection_bar_job)
        app._selection_bar_job = None
        mark_lines(app)
        app.sync_selection_bar()
    app._selection_bar_job = app._register_after(app.root.after_idle(update))


def mark_lines(app):
    """Färbt einen ausgewählten mehrzeiligen Punkt über alle seine Zeilen (HQA-029).

    Tk färbt nur die angeklickte Zeile. Die übrigen Zeilen desselben Punkts
    tragen deshalb den Tag `selected_line`; ausgewählt bleibt allein die
    angeklickte, damit Sammelaktionen jeden Punkt einmal zählen.
    """
    tree = app.tree
    chosen = set(tree.selection())
    owners = {row.split(app.CONTINUATION_IID_MARKER, 1)[0] for row in chosen}
    lines = {row for row in tree.tag_has("continuation") if row.split(app.CONTINUATION_IID_MARKER, 1)[0] in owners}
    wanted = {row for row in lines | owners if row not in chosen and tree.exists(row)}
    marked = set(tree.tag_has("selected_line"))
    for row in marked - wanted:
        app._tree_tag_remove(tree, "selected_line", row)
    for row in wanted - marked:
        app._tree_tag_add(tree, "selected_line", row)
    if marked != wanted:
        app.sync_row_action_colors()


def lines_height(app, row, bbox):
    """Höhe eines Punkts samt seinen sichtbaren Folgezeilen; sie stehen immer direkt unter ihm."""
    bottom, number = bbox[1] + bbox[3], 0
    while app.tree.exists(line := f"{row}{app.CONTINUATION_IID_MARKER}{number}") and (box := app.tree.bbox(line)):
        bottom, number = box[1] + box[3], number + 1
    return min(bottom, app.tree.winfo_height()) - bbox[1]


def clear_selection(app):
    app.tree.focus_set()
    app.clear_tree_selection()
    app.sync_selection_bar()


def show_overflow(app):
    app._destroy_item_context_menu()
    menu = app.build_item_context_menu()
    if menu is not None:
        app._item_context_menu = menu
        app._popup_at_widget(menu, app.selection_overflow_button)


def layout(app):
    """Behält Anzahl, Planung und Aufheben in einer Zeile."""
    frame = getattr(app, "button_frame", None)
    if frame is None or frame.winfo_width() <= 1:
        return
    bar = app.selection_bar.inner
    count = app.selection_count_label
    core = (app.plan_button, app.clear_selection_button)
    extra = (app.flag_button, app.due_button, app.labels_button, app.delete_button)
    full_width = count.winfo_reqwidth() + 10 + sum(
        button.winfo_reqwidth() + 6 for button in (*core, *extra))
    if not regular_view(app):
        buttons = (app.plan_button,)
    elif frame.winfo_width() >= full_width:
        buttons = (*core, *extra)
    else:
        buttons = (*core, app.selection_overflow_button)
    if buttons == getattr(app, "_action_density_columns", None):
        return
    app._action_density_columns = buttons
    for widget in (count, *core, *extra, app.selection_overflow_button):
        widget.grid_forget()
    for column in range(7):
        bar.columnconfigure(column, weight=0, uniform="")
    count.grid(row=0, column=0, sticky="w", padx=(0, 10))
    for column, button in enumerate(buttons, 1):
        bar.columnconfigure(column, weight=1)
        button.grid(row=0, column=column, sticky="ew", padx=(0, 6))


def plan_labels():
    return {
        "today": i18n.t("calendar.today", "Heute"),
        "tomorrow": i18n.t("calendar.tomorrow", "Morgen"),
        "weekend": i18n.t("ui.quick_plan.weekend", "Wochenende"),
        "next_week": i18n.t("ui.build_home_week_menu.next_week", "Nächste Woche"),
        "date": i18n.t("ui.home_batch.date", "Datum"),
        "unplan": i18n.t("ui.render_calendar.no_day", "Ohne Tag"),
    }


def plan_scope(app):
    return app.active_list_id if regular_view(app) else None


def scope_valid(app, scope, identities):
    if scope is None:
        return True
    if (scope == plan_scope(app) and
            len(visible_ids(app.tree, identities)) == len(identities) and
            len(app.quick_plan_items(identities)) == len(identities)):
        return True
    app.show_warning(i18n.t("ui.choose_quick_plan.schedule", "Einplanen"),
                     i18n.t("ui.group_selected_items.the_selection_has_changed_2",
                            "Die Auswahl hat sich inzwischen geändert"))
    return False


def apply_plan(app, identities, day, toast):
    """Nutzt denselben Schreib- und Rücknahmepfad wie andere Punktänderungen."""
    items = {item["id"]: item for item in app.quick_plan_items(identities)}
    changed = planning.changed_ids(items.values(), day)
    if not changed or app.refresh_data_lock() is False or app._data_read_only:
        return 0
    rows, focus, scroll = app.tree.selection(), app.tree.focus(), app.tree.yview()
    with app.item_change(changed, restore=False, local=True, rollback_failed=True) as change:
        for identity in changed:
            items[identity]["planned_date"] = day
        change.mark()
    restore_selection(app, rows, focus)
    if scroll:
        app.tree.yview_moveto(scroll[0])
    app.sync_selection_bar()
    if not change.saved:
        return 0
    if toast:
        count = len(changed)
        if day is None:
            message = (i18n.t("toast.task_without_workday", "1 Aufgabe ohne Bearbeitungstag") if count == 1
                       else i18n.t("toast.tasks_without_workday", "{n} Aufgaben ohne Bearbeitungstag", n=count))
        else:
            message = i18n.t("toast.tasks_planned", "{n} Aufgaben für {day} eingeplant · {available}",
                             n=count, day=app.relative_day_text(day), available=app.planning_available_text(day))
        app.show_undo_toast(message)
    return len(changed)
