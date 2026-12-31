# SPDX-License-Identifier: MPL-2.0
"""Glide composition and editor routes for the common settings window."""

import base64
import tkinter as tk

import appearance
import backdrop
import font_catalog
import form_dialog
import i18n
import render_retention
import sidebar_policy
from glide_bento.settings_view import SettingsView
from glide_shell.custom_controls import GlideCheckbutton
from glide_shell.controls import padded_entry
from settings_host import SettingsHost
from settings_inventory import DIALOG_FIELDS, HOST_ACTIONS


COLORS = dict(zip(("accent", "clear", "due_action", "export", "flag", "delete", "import", "muted"),
                  ("purple", "blue", "turquoise", "green", "yellow", "red", "brown", "contrast_gray")))
CHOICE_LABELS = {
    "startup_view": ("startup", {}),
    "week_start": ("week_start", {}),
    "action_feedback": ("feedback", {}),
    "ui_font_size": ("font_size", dict(zip(("klein", "mittel", "gross", "sehr_gross"),
                                         ("small", "medium", "large", "very_large")))),
    "ui_font_weight": ("font_weight", dict(zip(("Automatisch", "Standard", "Kräftig"),
                                              ("auto", "standard", "bold")))),
    "language": ("language", {}),
}


def settings_context(app):
    """Reuse the window only while every input to the editor is still current."""
    return render_retention.snapshot((
        tuple((field.key, app.settings.get(field.key)) for field in DIALOG_FIELDS),
        app.theme, i18n.get_language(), app.paths.settings_file,
        tuple((entry.get("id"), app.list_path_title(entry)) for entry in app.lists),
    ))


def schedule_settings_shortcut(app):
    """Run the Aqua shortcut and native menu request as one modal opening."""
    controller = getattr(app, "_settings_controller", None)
    if getattr(app, "_settings_open_pending", False) or (
        controller is not None and getattr(controller.dialog, "_glide_modal_active", False)
    ):
        return

    def open_once():
        try:
            app.show_settings_dialog()
        finally:
            app._settings_open_pending = False

    app._settings_open_pending = True
    if app.after_scope().after_idle(open_once) is None:
        app._settings_open_pending = False


def open_settings_dialog(app, monogram_factory, initial=None):
    current = getattr(app, "_settings_controller", None)
    if current is not None and getattr(current.dialog, "_glide_modal_active", False):
        app.bring_dialog_to_front(current.dialog)
        if initial:
            current.view.select(initial)
        return
    if app.root.state() == "iconic":
        app.root.deiconify()  # ein Dialog über einem minimierten Hauptfenster bliebe unsichtbar
    context = settings_context(app)
    if current is not None:
        if current.context == context:
            current.run(reopening=True, initial=initial)
            return
        current.dialog.destroy()
    dialog = app._new_dialog(i18n.t("settings.title"), withdrawn=True,
                             resizable=(True, True), minsize=(620, 480))
    try:
        current = SettingsDialog(app, dialog, monogram_factory)
        current.context = context
        app._settings_controller = current
        app._settings_dialog = dialog
        app._center_dialog(dialog, min_width=850, min_height=650)
        current.run(initial=initial)
    except Exception:
        if dialog.winfo_exists():
            dialog.destroy()
        raise


class SettingsDialog:
    def __init__(self, app, dialog, monogram_factory):
        self.app = app
        self.dialog = dialog
        self.host = SettingsHost(app)
        self.draft = self.host.draft
        self.monogram_factory = monogram_factory
        self.previous_language = app.settings.get("language", "system")
        dialog._glide_modal_finished = tk.BooleanVar(master=dialog, value=False)
        dialog.glide_close = self.cancel
        dialog.bind("<Destroy>", self.closed, add="+")
        actions = {}
        for name, (group, category, label, _) in HOST_ACTIONS.items():
            # Data storage currently shares its card with the data category's history preference.
            if group == "data":
                group = self.host.registry.get("history_enabled").group
            actions.setdefault((category, group), []).append((i18n.t(label), lambda n=name: self.run_action(n)))
        routes = {route: getattr(self, route) for route in {field.renderer for field in DIALOG_FIELDS if field.renderer}}
        renderers = {field.key: routes[field.renderer] for field in DIALOG_FIELDS if field.renderer}
        renderers.update({key: self.choice for key in (*CHOICE_LABELS, "accent_color", "background_color")})
        renderers.update({field.key: self.number for field in DIALOG_FIELDS if field.kind == "int"})
        renderers["profile_logo"] = self.profile_logo
        self.view = SettingsView(
            dialog, app.glide_bento_context(), self.host.registry, self.draft,
            language=i18n.get_language(), title=i18n.t("settings.title"),
            renderers=renderers, card_actions=actions, on_validate=self.host.validate,
            on_save=self.host.persist, on_saved=self.saved, on_close=self.cancel, modal=True,
            texts={"close": i18n.t("button.cancel")}, nav_width=168, pages=app.settings_product_pages(),
        )
        self.view.pack(fill="both", expand=True)
        dialog.settings_view = self.view
        dialog.protocol("WM_DELETE_WINDOW", self.cancel)
        dialog.bind("<Escape>", self.cancel)
        dialog.bind("<Return>", self.submit)

    def run(self, *, reopening=False, initial=None):
        dialog = self.dialog
        if reopening:
            if self.view.draft.is_dirty():
                self.view.discard()
            self.host.reconcile_design_pair()
            form_dialog.place_again(dialog, self.app.root, share=self.app.DIALOG_MAX_SCREEN_SHARE)
        if self.view.search_var.get():
            self.view.search_var.set("")
        target = initial if initial in self.view.nav_items else "general"
        if self.view.active != target:
            self.view.select(target)
        self.view.canvas.yview_moveto(0)
        self.view.nav_canvas.yview_moveto(0)
        dialog._glide_modal_finished.set(False)
        # Der Fokus gilt schon vor der Anzeige; Tk setzt ihn, sobald die Zeile sichtbar ist.
        self.view.nav_items[target].focus_set()
        self.app._schedule_windows_chrome_theme(dialog)
        form_dialog.watch_placement(dialog)
        self.app.run_modal(dialog)

    def cancel_chrome_retries(self):
        dialog = self.dialog
        for job in tuple(getattr(dialog, "_glide_chrome_jobs", ())):
            self.app.root.after_cancel(job)
            self.app._after_ids.discard(job)
        dialog._glide_chrome_jobs = set()

    def cancel(self, _event=None):
        self.cancel_chrome_retries()
        form_dialog.keep_placement(self.dialog, self.app.root)
        self.dialog.grab_release()
        self.dialog.withdraw()
        self.dialog._glide_modal_finished.set(True)
        return "break"

    def closed(self, event):
        if event.widget is self.dialog:
            self.cancel_chrome_retries()
            self.dialog._glide_modal_finished.set(True)
            if getattr(self.app, "_settings_dialog", None) is self.dialog:
                self.app._settings_dialog = None
                self.app._settings_controller = None

    def submit(self, _event=None):
        self.view.save()
        return "break"

    def saved(self, written):
        self.dialog.destroy()
        if written:
            self.apply_saved_settings()

    def apply_saved_settings(self):
        app = self.app
        previous_lang = self.previous_language
        chosen_lang_code = app.settings.get("language", "system")
        i18n.set_language(chosen_lang_code)
        if chosen_lang_code != previous_lang:
            app.create_menubar()
            app.templates = app.localize_builtin_templates(getattr(self, "templates", []))
        app._ui_font_family = None
        app._font_families = None
        app._header_cap_font = None
        app._header_subtitle_font = None
        app._sidebar_row_font = None
        app._system_row_font = None
        app._task_row_font = None
        app._label_column_width = None
        app._due_column_width = None
        app.apply_ui_font()
        app.apply_theme()
        if chosen_lang_code != previous_lang:
            app._home_signature = None  # Startseite in der neuen Sprache neu aufbauen
            app.refresh_sidebar_locale()
            editor = app.current_drawing_editor()
            if editor is not None:
                editor.refresh_locale()
        app.update_sidebar_list()
        app.update_header_title()
        app.refresh_tree()
        if chosen_lang_code != previous_lang:
            # Menüs, Ansichten und Dialoge wechseln sofort; einige beim Start gebaute
            # Leisten des Hauptfensters erst mit dem nächsten Start (V1.79).
            app._register_after(app.root.after(80, lambda: app.show_info(
                i18n.t("ui.settings.language_changed", "Sprache geändert"),
                i18n.t("ui.settings.language_restart_hint",
                             "Menüs, Ansichten und Dialoge erscheinen jetzt in der neuen Sprache. "
                             "Einige feste Leisten des Hauptfensters wechseln nach einem Neustart von Glide."))))

    def run_action(self, name):
        focus = self.dialog.focus_get()
        previous_paths = self.app.paths
        self.host.run_action(name)
        if self.dialog.winfo_exists():
            if self.app.paths != previous_paths:
                self.previous_language = self.app.settings.get("language", "system")
                self.view.context = self.app.glide_bento_context()
                self.view.set_language(i18n.get_language())
            if name == "show_home_tiles_dialog":
                stats = self.view.controls.get("show_home_stats")
                if stats is not None:
                    stats.variable.set(self.draft.value("show_home_stats"))
            if focus is not None and focus.winfo_exists():
                focus.focus_set()

    @staticmethod
    def watch(widget, draft, keys, callback):
        stop = draft.subscribe(lambda key: callback() if key in keys else None)
        widget.bind("<Destroy>", lambda event: stop() if event.widget is widget else None, add="+")

    @staticmethod
    def frame(row):
        return tk.Frame(row, bg=row.cget("bg"))

    @staticmethod
    def text(parent, view, text):
        label = tk.Label(parent, text=text, bg=parent.cget("bg"), fg=view.context.resolve_color("text_muted"),
                         font=view.context.resolve_font(view.context.tokens.font_size_small), anchor="w", justify="left")
        label.pack(fill="x")
        label.bind("<Configure>", lambda event: label.configure(wraplength=max(1, event.width - form_dialog.TEXT_MARGIN))
                   if int(label.cget("wraplength")) != max(1, event.width - form_dialog.TEXT_MARGIN) else None)
        return label

    @staticmethod
    def entry(parent, view, var, width, *, layout=None, **kwargs):
        color = view.context.resolve_color
        widget = padded_entry(parent, textvariable=var, width=width, bg=color("input"), fg=color("text_primary"),
                              insertbackground=color("text_primary"), relief="flat", highlightthickness=1,
                              highlightbackground=view._c("input_border"), highlightcolor=view._c("focus"), takefocus=True,
                              font=view.context.resolve_font(view.context.tokens.font_size_body), **kwargs)
        widget.field_frame.pack(**({"fill": "x"} if layout is None else layout))
        return widget

    @staticmethod
    def _untrace(event, widget, variable, trace):
        if event.widget is widget:
            try:
                variable.trace_remove("write", trace)
            except tk.TclError:
                pass

    @staticmethod
    def _trace(widget, variable, callback):
        trace = variable.trace_add("write", callback)
        widget.bind("<Destroy>", lambda event, w=widget, v=variable, t=trace: SettingsDialog._untrace(event, w, v, t), add="+")
        return trace

    def picker(self, row, labels, selected, change, colors=None):
        variable = tk.StringVar(master=row, value=labels.get(selected, ""))
        widget, _button = self.app._make_option_menu(row, variable, tuple(labels.values()), option_colors=colors)
        keys = {label: key for key, label in labels.items()}
        self._trace(widget, variable, lambda *_: change(keys[variable.get()]) if variable.get() in keys else None)
        widget.variable = variable
        return widget

    def choice(self, row, setting, draft, view):
        parent = self.frame(row)
        key = setting.key
        if key in ("accent_color", "background_color"):
            labels = {color: i18n.t(f"settings.color.{label}") for color, label in COLORS.items()}
            labels.update({color: i18n.t(f"settings.background.{color}") for color in ("default", "surface")})
        else:
            prefix, keys = CHOICE_LABELS[key]
            labels = {value: i18n.t(f"settings.{prefix}.{keys.get(value, value)}") for value in setting.choices}
        labels = {value: labels[value] for value in setting.choices}

        def change(value):
            if draft.value(key) == value:
                return
            draft.set(key, value)
            if key == "startup_view":
                if value == "list" and draft.value("startup_list_id") not in self.host.list_ids() and self.app.lists:
                    draft.set("startup_list_id", self.app.lists[0]["id"])
                view.select(view.active)
                view.focus_setting("startup_list_id" if value == "list" else key)

        colors = {labels[k]: k for k in labels if k in COLORS} if key == "accent_color" else None
        selector = self.picker(parent, labels, draft.value(key), change, colors)
        selector.pack(fill="x")
        self.watch(selector, draft, {key}, lambda: selector.variable.set(labels[draft.value(key)])
                   if selector.variable.get() != labels[draft.value(key)] else None)
        if key == "startup_view":
            self.text(parent, view, i18n.t(f"settings.startup_hint.{draft.value(key)}"))
        for field, info in (("background_color", "background_note"), ("action_feedback", "feedback.help")):
            if key == field:
                self.text(parent, view, i18n.t(f"settings.{info}"))
        return parent

    def startup_list(self, row, setting, draft, view):
        labels = {}
        used = set()
        for entry in self.app.lists:
            key, label = entry["id"], self.app.list_path_title(entry)
            unique = label
            index = 2
            while unique in used:
                unique = f"{label} ({index})"
                index += 1
            labels[key] = unique
            used.add(unique)
        if not labels:
            label = self.text(row, view, i18n.t("settings.no_lists"))
            label.configure(takefocus=True, highlightthickness=view.context.tokens.focus_width,
                            highlightbackground=row.cget("bg"), highlightcolor=view.context.resolve_color("focus"))
            return label
        return self.picker(row, labels, draft.value(setting.key), lambda value: draft.set(setting.key, value))

    def number(self, row, setting, draft, view):
        key = setting.key
        raw = draft.raw(key)
        var = tk.StringVar(master=row, value=draft.value(key) if raw is None else raw)
        name = {"daily_capacity_minutes": "daily_capacity", "calendar_buffer_minutes": "calendar_buffer"}.get(key)
        widget = self.entry(row, view, var, 10, **({"name": name} if name else {}))
        widget.variable = var
        self._trace(widget, var, lambda *_: self.host.set_number(key, var.get()))
        return widget

    def profile_logo(self, row, setting, draft, view):
        parent = self.frame(row)
        value = draft.raw(setting.key)
        var = tk.StringVar(master=parent, value=draft.value(setting.key) if value is None else value)
        widget = self.entry(parent, view, var, 5, layout={"side": "left", "fill": "x", "expand": True})
        widget.variable = var
        preview = self.monogram_factory(parent, draft.value(setting.key), *self.app.monogram_colors(),
                                        bg_color=parent.cget("bg"), size=56, radius=14)
        preview.pack(side="right", padx=(view.context.tokens.gap_compact, 0))

        def color_preview():
            tone = self.app.theme.get(draft.value("accent_color"), self.app.theme["accent"])
            fill, text = self.app.monogram_colors(tone)
            preview.set_colors(fill=fill, text_color=text)

        self.watch(preview, draft, {"accent_color"}, color_preview)
        color_preview()

        def update():
            draft.set(setting.key, var.get(), raw=var.get())
            preview.set_text("".join(char for char in var.get() if char.isalnum())[:3] or "G")

        self._trace(widget, var, lambda *_: update())
        return parent

    def font_family(self, row, setting, draft, view):
        parent = self.frame(row)
        key = setting.key
        labels = {style.family: i18n.t(f"settings.font_style.{style.key}", style.label)
                  for style in font_catalog.STYLES}
        current = font_catalog.style_for(draft.value(key))
        selector = self.picker(parent, labels, current.family, lambda value: draft.set(key, value))
        selector.pack(fill="x")
        sample = self.text(parent, view, labels[current.family])
        def update():
            style = font_catalog.style_for(draft.value(key))
            sample.configure(text=labels[style.family], font=(style.default_family, view.context.tokens.font_size_body))
        self.watch(sample, draft, {key}, update)
        update()
        return parent

    def check(self, row, view, label, variable, command, **kwargs):
        color = view.context.resolve_color
        return GlideCheckbutton(row, text=label, variable=variable, command=command, bg=row.cget("bg"),
                                fg=color("text_primary"), selectcolor=color("input"),
                                highlightcolor=color("focus"),
                                font=view.context.resolve_font(view.context.tokens.font_size_small), **kwargs)

    def design(self, row, setting, draft, view):
        key = setting.key
        if key == "backdrops":
            return self.backdrops(row, setting, draft, view)
        if key == "design_auto":
            variable = tk.BooleanVar(master=row, value=bool(draft.value(key)))
            box = self.check(row, view, i18n.t("settings.auto_light_dark"), variable,
                             lambda: draft.set(key, appearance.pair_for(draft.value("design"), self.app.DESIGNS)
                                               if variable.get() else {}), name="setting_design_auto")
            box.variable = variable
            return box

        parent = self.frame(row)
        designs = self.app.DESIGN_ORDER
        labels = {design: i18n.t(f"settings.design.{design}.name") for design in designs}

        def change(value):
            draft.set(key, value)
            if draft.value("design_auto"):
                draft.set("design_auto", appearance.pair_for(value, self.app.DESIGNS))

        self.picker(parent, labels, draft.value(key), change,
                    {labels[name]: self.app.DESIGN_SWATCH[name] for name in designs}).pack(fill="x")
        note = self.text(parent, view, "")
        def update():
            note.configure(text=i18n.t(f"settings.design.{draft.value(key)}.note"))
        self.watch(note, draft, {key}, update)
        update()
        self.text(parent, view, i18n.t("settings.design_note"))
        return parent

    def backdrops(self, row, setting, draft, view):
        parent = self.frame(row)
        tokens = view.context.tokens
        color = view.context.resolve_color
        key = setting.key
        canvases = {}
        images = []

        def highlight():
            current = draft.value(key).get(draft.value("design"), backdrop.NONE_KEY)
            for preset, preview in canvases.items():
                preview.configure(highlightbackground=color("focus" if preset == current else "line"))

        def draw():
            for child in parent.winfo_children():
                child.destroy()
            canvases.clear()
            images.clear()
            design = draft.value("design")
            ground = self.app.THEMES[self.app.DESIGNS[design]["base"]]["bg"]
            presets = [(backdrop.NONE_KEY, i18n.t("settings.backdrop.off"), None)]
            presets.extend((preset.key, i18n.t(f"settings.backdrop.{design}.{preset.key}", preset.name), preset)
                           for preset in backdrop.presets_for(design))
            for index, (name, label, preset) in enumerate(presets):
                cell = self.frame(parent)
                cell.grid(row=index // 2, column=index % 2, sticky="ew",
                          padx=(0, tokens.gap_compact), pady=(0, tokens.gap_compact))
                preview = tk.Canvas(cell, width=96, height=56, bg=ground, bd=0, takefocus=True,
                                    highlightthickness=tokens.focus_width, highlightcolor=color("focus"))
                preview.pack(anchor="w")
                preview.accessible_label = label
                canvases[name] = preview
                self.text(cell, view, label)
                if preset is not None:
                    rgb, width, height, scale = backdrop.render_scaled(preset, 96, 56, ground)
                    image = tk.PhotoImage(master=preview, data=base64.b64encode(backdrop.encode_png(rgb, width, height)))
                    image = image.zoom(scale)
                    images.append(image)
                    preview.create_image(0, 0, image=image, anchor="nw")

                def select(_event, chosen=name, control=preview):
                    values = draft.value(key)
                    if chosen == backdrop.NONE_KEY:
                        values.pop(design, None)
                    else:
                        values[design] = chosen
                    draft.set("background_color", "default")
                    draft.set(key, values)
                    control.focus_set()
                    return "break"

                for sequence in ("<Button-1>", "<space>", "<Return>"):
                    preview.bind(sequence, select)
            highlight()

        for column in range(2):
            parent.columnconfigure(column, weight=1, uniform="preset")
        self.watch(parent, draft, {"design"}, draw)
        self.watch(parent, draft, {key}, highlight)
        draw()
        return parent

    def sidebar_sections(self, row, setting, draft, view):
        parent = self.frame(row)
        sections = self.frame(parent)
        sections.pack(fill="x")
        key = setting.key
        order_key = "sidebar_section_order"
        targets_key = "sidebar_open_targets"
        tokens = view.context.tokens
        rows = {}
        visibility = draft.value(key)
        for section in sidebar_policy.SECTIONS:
            entry = rows[section] = self.frame(sections)
            var = tk.BooleanVar(master=entry, value=visibility[section])

            def toggle(section=section, variable=var):
                current = draft.value(key)
                current[section] = variable.get()
                draft.set(key, current)

            checkbox = self.check(entry, view, self.app.sidebar_section_title(section), var, toggle)
            checkbox.pack(fill="x")
            self.watch(checkbox, draft, {key}, lambda sec=section, v=var: v.set(draft.value(key)[sec]))
            moves = self.frame(entry)
            moves.pack(fill="x")
            for delta, direction in ((-1, "up"), (1, "down")):
                def move(sec=section, shift=delta):
                    order = draft.value(order_key)
                    index = order.index(sec)
                    target = index + shift
                    if 0 <= target < len(order):
                        order[index], order[target] = order[target], order[index]
                        draft.set(order_key, order)

                button = view.context.make_button(moves, i18n.t(f"settings.sidebar.{direction}"), move, "button_bg")
                button.pack(side="left", padx=(0, tokens.gap_compact))

        def layout():
            for section in draft.value(order_key):
                line = rows[section]
                line.pack_forget()
                line.pack(fill="x", pady=(0, tokens.gap_compact))

        def reset():
            for field in (key, order_key, targets_key):
                draft.set(field, self.host.registry.get(field).default)

        self.watch(sections, draft, {order_key}, layout)
        layout()
        view.context.make_button(parent, i18n.t("settings.sidebar.reset"), reset, "button_bg").pack(anchor="w")
        return parent

    def weekday_capacity(self, row, setting, draft, view):
        parent = self.frame(row)
        key = setting.key
        raw = draft.raw(key)
        values = raw if raw is not None else ["" if value is None else str(value) for value in draft.value(key)]
        variables = []
        fields = []
        for index, day in enumerate(("mon", "tue", "wed", "thu", "fri", "sat", "sun")):
            line = self.frame(parent)
            line.pack(fill="x")
            var = tk.StringVar(master=line, value=values[index])
            variables.append(var)
            field = self.entry(line, view, var, 5, layout={"side": "right"}, name=f"weekday_capacity_{index}")
            fields.append(field)
            field.variable = var
            self.text(line, view, i18n.t(f"settings.weekday.full.{day}"))
        for field, var in zip(fields, variables):
            self._trace(field, var, lambda *_: self.host.set_weekdays([value.get() for value in variables]))
        parent.settings_focus_target = lambda: fields[self.host.invalid_weekday or 0]
        self.text(parent, view, i18n.t("settings.goal_capacity_note"))
        return parent
