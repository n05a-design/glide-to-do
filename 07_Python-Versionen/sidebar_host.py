# SPDX-License-Identifier: MPL-2.0
"""G6.2 (D113, Variante A): Glide-Adapter für WorkspaceHost und Seitenleistenzustände.

Trennt die fachliche Seitenleistensteuerung von der neutralen Shell-Mechanik:
- `SidebarStateBridge` (Tk-frei): verlustfreie Abbildung zwischen
  `sidebar_visible`/`sidebar_narrow` und den drei Shell-Zuständen
  (`expanded`, `compact`, `hidden`), inklusive Rollback bei Speicherfehler.
- `GlideNavigationAdapter`: langlebiger Navigationsadapter für
  `WorkspaceHost(..., navigation_factory=...)`, der erweiterte und kompakte
  Inhalte beim Zustands-, Theme- und Sprachwechsel ohne Widget-Zerstörung hält.
- `ListAppWorkspaceController` & `mount_listapp_workspace_host`: produktive Einhängung in `ListApp`.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import font as tkfont

import core_accessibility as glide_core_accessibility
import i18n as glide_i18n
import ui_design as glide_design
from glide_shell.controls import ShellButton
from glide_shell import design_contract
from glide_shell.workspaces import (
    SETTINGS_GLYPH,
    SIDEBAR_STATES,
    ScrollRouter,
    Workspace,
    WorkspaceHost,
    WorkspaceRegistry,
    effective_sidebar_state,
    migrate_sidebar_state,
    sidebar_toggle_action,
)

SYSTEM_ICON_WIDTH = 28
# Entspricht dem festen linken Zellabstand der Systemnavigation (ttk.Treeview, 4 px).
SYSTEM_TEXT_GAP = glide_design.SPACING[4]
SYSTEM_TEXT_INSET = SYSTEM_ICON_WIDTH + SYSTEM_TEXT_GAP
RAIL_WIDTH = design_contract.value("width.nav_compact")
SYSTEM_ICON_RISE = 2
_MISSING = object()
_DEFAULT_LABELS = {
    "collapse": "Leiste verschmälern",
    "hide": "Leiste ausblenden",
    "show": "Leiste einblenden",
    "settings": "Einstellungen",
}


def label_text_gap(label):
    """Packabstand hinter der Symbolspalte, mit dem der Text eines Labels auf der Textachse beginnt.

    Tk zählt Rahmen und Innenabstand des Labels vor den Text; die Vorgabe für
    den Rahmen unterscheidet sich je Plattform (Windows 2 px, X11 1 px).
    """
    own = sum(label.winfo_pixels(label.cget(option)) for option in ("borderwidth", "padx", "highlightthickness"))
    return max(0, SYSTEM_TEXT_GAP - own)


def pack_caption(label, start=0, pady=0):
    """Packt eine Zeilenbeschriftung auf die Textachse; `start` ist die noch freie Breite davor."""
    label.pack(side="left", fill="x", expand=True, padx=(start + label_text_gap(label), 0), pady=pady)


def paint_collapsed_header(label, marker_image, theme, text):
    """Eingeklappte Ansichten: Pfeil und Text auf den Achsen der Systemnavigation (HQA-017)."""
    marker = marker_image(label, "▸", label.cget("font"), theme["muted"])
    slot = tk.PhotoImage(master=label, width=SYSTEM_TEXT_INSET, height=marker.height())
    slot.tk.call(slot, "copy", marker, "-to", (SYSTEM_ICON_WIDTH - marker.width()) // 2, 0)
    label._icon_slot = slot
    label.configure(text=text, image=slot, compound="left", bd=0, padx=0, pady=2,
                    bg=theme["card"], fg=theme["muted"])


def sidebar_labels(translate=None):
    """Lokalisierte Beschriftungen für Umschalter und Einstellungsfuß."""
    if translate is None:
        return dict(_DEFAULT_LABELS)
    return {
        "collapse": translate("sidebar.toggle.collapse", _DEFAULT_LABELS["collapse"]),
        "hide": translate("sidebar.toggle.hide", _DEFAULT_LABELS["hide"]),
        "show": translate("sidebar.toggle.show", _DEFAULT_LABELS["show"]),
        "settings": translate("settings.title", _DEFAULT_LABELS["settings"]),
    }


def release_other_sections(app, tree):
    """Nimmt die Markierung in allen anderen Bereichen der Seitenleiste zurück (HQA-031).

    Markiert ist höchstens ein Bereich: Bleibt eine zweite Zeile stehen, gilt
    für die Anzeige und für Aktionen die alte, und der Klick bewirkt nichts.
    """
    for other in (getattr(app, "system_listbox", None), *app.sidebar_trees()):
        if other is not None and other is not tree and other.selection():
            other.selection_remove(*other.selection())


class SidebarStateBridge:
    """Tk-freie Brücke zwischen Glides Format-2-Einstellungen und D113-Zuständen."""

    @staticmethod
    def state_from_settings(settings):
        if not isinstance(settings, dict):
            return "expanded"
        raw_visible = settings.get("sidebar_visible", True)
        raw_narrow = settings.get("sidebar_narrow", False)
        visible = raw_visible if isinstance(raw_visible, bool) else True
        narrow = raw_narrow if isinstance(raw_narrow, bool) else False
        return migrate_sidebar_state(visible=visible, narrow=narrow)

    @staticmethod
    def preferred_visible_state(settings):
        """Bevorzugter sichtbarer Zustand aus `sidebar_narrow`."""
        narrow = settings.get("sidebar_narrow") if isinstance(settings, dict) else False
        return "compact" if narrow is True else "expanded"

    @staticmethod
    def settings_for_state(state, *, current_settings=None):
        if state == "expanded":
            return {"sidebar_visible": True, "sidebar_narrow": False}
        if state == "compact":
            return {"sidebar_visible": True, "sidebar_narrow": True}
        if state == "hidden":
            raw_narrow = current_settings.get("sidebar_narrow") if isinstance(current_settings, dict) else False
            narrow = raw_narrow if isinstance(raw_narrow, bool) else False
            return {"sidebar_visible": False, "sidebar_narrow": narrow}
        raise ValueError(f"unknown sidebar state {state!r}")

    @classmethod
    def toggle_visibility_target(cls, settings):
        """Zielzustand der separaten Sichtbarkeitsaktion (erhält `sidebar_narrow`)."""
        raw_vis = settings.get("sidebar_visible", True) if isinstance(settings, dict) else True
        visible = raw_vis if isinstance(raw_vis, bool) else True
        return "hidden" if visible else cls.preferred_visible_state(settings)

    @staticmethod
    def toggle_narrow_target(settings):
        """Zielzustand der separaten Schmal-Aktion (blendet die Leiste ein)."""
        raw_vis = settings.get("sidebar_visible", True) if isinstance(settings, dict) else True
        raw_nar = settings.get("sidebar_narrow", False) if isinstance(settings, dict) else False
        visible = raw_vis if isinstance(raw_vis, bool) else True
        narrow = raw_nar if isinstance(raw_nar, bool) else False
        return "expanded" if (visible and narrow) else "compact"

    @staticmethod
    def effective_state(user_state, *, width=None, compact_below=0, hide_below=0,
                        compact_window=False, workspace_sidebar=True):
        if compact_window or not workspace_sidebar:
            return "hidden"
        return effective_sidebar_state(user_state, width, compact_below, hide_below)

    @classmethod
    def apply_user_state(cls, settings, target_state, save_settings):
        """Schreibt den Nutzerzustand in `settings` und rollt bei Fehler atomar zurück."""
        target = cls.settings_for_state(target_state, current_settings=settings)
        prev_vis = settings.get("sidebar_visible", _MISSING)
        prev_nar = settings.get("sidebar_narrow", _MISSING)
        settings["sidebar_visible"] = target["sidebar_visible"]
        settings["sidebar_narrow"] = target["sidebar_narrow"]
        try:
            saved = bool(save_settings())
        except BaseException:
            cls._restore_keys(settings, prev_vis, prev_nar)
            raise
        if not saved:
            cls._restore_keys(settings, prev_vis, prev_nar)
            return False
        return True

    @staticmethod
    def _restore_keys(settings, prev_vis, prev_nar):
        for key, prev in (("sidebar_visible", prev_vis), ("sidebar_narrow", prev_nar)):
            if prev is _MISSING:
                settings.pop(key, None)
            else:
                settings[key] = prev


class GlideNavigationAdapter:
    """Langlebiger Tk-Adapter für erweiterte und kompakte Glide-Navigation."""

    def __init__(self, parent, host=None, *, expanded_factory, compact_factory,
                 on_theme=None, on_labels=None, on_show=None, on_close=None, on_state=None):
        self.host = host
        bg = host.roles["card"] if host is not None else parent.cget("bg")
        self.widget = tk.Frame(parent, bg=bg)
        self.expanded_container = tk.Frame(self.widget, bg=bg)
        self.compact_container = tk.Frame(self.widget, bg=bg)
        self.expanded_content = self._mount(expanded_factory, self.expanded_container)
        self.compact_content = self._mount(compact_factory, self.compact_container)
        self._on_theme = on_theme
        self._on_labels = on_labels
        self._on_show = on_show
        self._on_close = on_close
        self._on_state = on_state
        self.labels = dict(host.labels) if host is not None else dict(_DEFAULT_LABELS)
        self.current_state = None
        self.closed = False

    @staticmethod
    def _mount(factory, container):
        content = factory(container)
        widget = getattr(content, "widget", content)
        if isinstance(widget, tk.Misc) and not widget.winfo_manager():
            widget.pack(fill="both", expand=True)
        return content

    def on_sidebar_state(self, state):
        if self.closed or state not in SIDEBAR_STATES:
            return
        self.current_state = state
        if state == "expanded":
            self.compact_container.pack_forget()
            if not self.expanded_container.winfo_manager():
                self.expanded_container.pack(fill="both", expand=True)
        elif state == "compact":
            self.expanded_container.pack_forget()
            if not self.compact_container.winfo_manager():
                self.compact_container.pack(fill="both", expand=True)
        else:
            self.expanded_container.pack_forget()
            self.compact_container.pack_forget()
        if callable(self._on_state):
            self._on_state(state)

    def set_theme(self, roles):
        if self.closed:
            return
        card = roles["card"]
        for frame in (self.widget, self.expanded_container, self.compact_container):
            frame.configure(bg=card)
        if callable(self._on_theme):
            self._on_theme(roles)

    def set_labels(self, labels):
        self.labels = dict(labels)
        if not self.closed and callable(self._on_labels):
            self._on_labels(dict(labels))

    def on_show_workspace(self, workspace_id):
        if not self.closed and callable(self._on_show):
            self._on_show(workspace_id)

    def on_close(self):
        if self.closed:
            return
        self.closed = True
        if callable(self._on_close):
            self._on_close()


class G62WorkspacePrototype:
    """Abgegrenzte, nicht produktiv aktivierte G6.2-Integrationsfassade."""

    def __init__(self, host, settings, save_settings):
        self.host = host
        self.settings = settings
        self.save_settings = save_settings
        self.compact_window = False
        self._closed = False
        self.host.on_sidebar_state = self._persist_state

    def _persist_state(self, target_state):
        return SidebarStateBridge.apply_user_state(self.settings, target_state, self.save_settings)

    @property
    def user_state(self):
        return self.host.sidebar_user_state

    @property
    def state(self):
        return self.host.sidebar_state

    def set_state(self, target_state, persist=True):
        if target_state not in SIDEBAR_STATES:
            raise ValueError(f"unknown sidebar state {target_state!r}")
        return self.host.set_sidebar_state(target_state, persist=persist)

    def toggle(self):
        return self.host.toggle_sidebar()

    def toggle_visibility(self):
        target = SidebarStateBridge.toggle_visibility_target(self.settings)
        return self.set_state(target, persist=True)

    def toggle_narrow(self):
        target = SidebarStateBridge.toggle_narrow_target(self.settings)
        return self.set_state(target, persist=True)

    def bind_shortcuts(self, widget, *, toggle_sequence=None, visibility_sequence=None, narrow_sequence=None):
        """Verknüpft Tastaturkürzel mit demselben transaktionalen Umschaltweg."""
        bindings = []
        for sequence, action in (
            (toggle_sequence, self.toggle),
            (visibility_sequence, self.toggle_visibility),
            (narrow_sequence, self.toggle_narrow),
        ):
            if sequence:
                funcid = widget.bind(sequence, lambda _e, fn=action: (fn(), "break")[1], add="+")
                bindings.append((sequence, funcid))
        return bindings

    def set_available_width(self, width):
        return self.host.set_available_width(width)

    def set_compact_window(self, active):
        self.compact_window = bool(active)
        return self.host.set_sidebar_suppressed(self.compact_window)

    def set_theme(self, roles):
        self.host.set_theme(roles)

    def set_language(self, translate=None):
        self.host.set_labels(sidebar_labels(translate))

    def close(self):
        if self._closed:
            return
        self._closed = True
        self.host.close()


def _build_adapter_factory(expanded_factory, compact_factory, on_theme, on_labels, on_show, on_close):
    """Erzeugt die Navigationsfabrik für den G6.2-Prototyp."""
    def _nav_factory(parent, host):
        return GlideNavigationAdapter(
            parent,
            host,
            expanded_factory=expanded_factory,
            compact_factory=compact_factory,
            on_theme=on_theme,
            on_labels=on_labels,
            on_show=on_show,
            on_close=on_close,
        )
    return _nav_factory


def build_g62_workspace_prototype(
    master, *, workspaces, roles, settings, save_settings,
    expanded_factory, compact_factory, on_settings=None, on_change=None,
    translate=None, compact_below=0, hide_below=0,
    sidebar_width=250, compact_width=64,
    on_theme=None, on_labels=None, on_show=None, on_close=None,
):
    """Erstellt einen isolierten G6.2-WorkspaceHost samt langlebigem Glide-Navigationsadapter."""
    registry = WorkspaceRegistry(workspaces)
    initial = SidebarStateBridge.state_from_settings(settings)
    nav_factory = _build_adapter_factory(
        expanded_factory, compact_factory, on_theme, on_labels, on_show, on_close
    )
    host = WorkspaceHost(
        master, registry, roles,
        on_change=on_change, sidebar_state=initial, on_settings=on_settings,
        labels=sidebar_labels(translate), compact_below=compact_below,
        hide_below=hide_below, sidebar_width=sidebar_width,
        compact_width=compact_width, toggle_in_actionbar=False,
        navigation_factory=nav_factory, show_actionbar=False, show_status=False,
    )
    return G62WorkspacePrototype(host, settings, save_settings)


class ListAppWorkspaceController:
    """Produktiver G6.2-Adapter zwischen ListApp und gemeinsamem WorkspaceHost."""

    def __init__(self, app, host, adapter, build_counts=None):
        self.app = app
        self.host = host
        self.adapter = adapter
        self._build_counts = build_counts if build_counts is not None else {"expanded": 0, "compact": 0}
        self._closed = False
        self._in_sync_nav = False

    def _persist_state(self, target_state):
        return SidebarStateBridge.apply_user_state(
            self.app.settings,
            target_state,
            lambda: self.app.save_settings(show_error=True),
        )

    def _on_adapter_state(self, state):
        if self._closed:
            return
        self._apply_outer_margins(state)
        self._sync_insets()
        if state == "compact" and getattr(self.app, "system_listbox", None) is not None:
            self.app.refresh_sidebar_rail()
        self.sync_nav_height()
        self._sync_toggle_button()
        self._sync_settings_button_accessibility()

    def _apply_outer_margins(self, state):
        if state not in ("expanded", "compact") or not self.host.sidebar.winfo_manager():
            return
        self.host.sidebar.pack_configure(padx=(0, self.app.HOME_CARD_GAP), pady=0)

    def _sync_insets(self):
        try:
            pad_lr = _expanded_sidebar_padding(self.host)
            if self.adapter.expanded_container.winfo_manager() == "pack":
                self.adapter.expanded_container.pack_configure(padx=pad_lr)
            if self.adapter.compact_container.winfo_manager() == "pack":
                self.adapter.compact_container.pack_configure(padx=4)
            button = self.host.settings_button
            if isinstance(button, _SettingsNavigationButton):
                button.pack_configure(**_settings_row_padding(self.host, pad_lr))
        except (tk.TclError, ValueError, TypeError):
            pass

    def anchor_header_controls(self, only_placed=False):
        """Setzt die Kopfgruppe neben den Seitenleistenschalter.

        Im Kompaktmodus zieht der Schalter in die kompakte Kopfzeile um. Die Gruppe
        bleibt dann an der ausgeblendeten Kopfzeile, sonst läge sie über deren Knöpfen.
        """
        controls = self.app.header_controls
        if only_placed and controls.winfo_manager() != "place":
            return
        if self.app.compact_mode_active():
            controls.place(in_=self.app.header_frame, relx=1.0, x=0, rely=0.5, anchor="e")
        else:
            controls.place(in_=self.app.sidebar_toggle_button, relx=0, x=-glide_design.SPACING[8], rely=0.5, anchor="e")

    def sync_end_gap(self, minimal):
        """Gibt den Endabstand bei minimaler Fensterhöhe den Listenzeilen zurück."""
        gap = glide_design.SPACING[4] if minimal else glide_design.header_layout()["sidebar_end_gap"]
        frame = self.host.sidebar_end_gap
        if int(frame.cget("height")) != gap:
            frame.configure(height=gap)

    def toggle_tooltip(self):
        action = sidebar_toggle_action(self.host.sidebar_state)
        return self.host.labels.get(action, _DEFAULT_LABELS[action])

    def _sync_toggle_button(self):
        button = getattr(self.app, "sidebar_toggle_button", None)
        if self._closed or button is None or not button.winfo_exists():
            return
        button._accessible_name = self.toggle_tooltip()
        glide_core_accessibility.bind_button(button)

    def _sync_settings_button_accessibility(self):
        if self._closed:
            return
        button = getattr(self.host, "settings_button", None)
        if button is None:
            return
        try:
            if not button.winfo_exists():
                return
        except tk.TclError:
            return
        name = self.host.labels.get("settings", _DEFAULT_LABELS["settings"])
        binding = getattr(button, "_glide_accessibility", None)
        if getattr(button, "_accessible_name", None) == name and binding is not None and not binding.closed:
            return
        button._accessible_name = name
        glide_core_accessibility.bind_button(button)

    def sync_nav_height(self, _event=None):
        if self._closed or self._in_sync_nav:
            return
        canvas = self.host.sidebar_canvas
        state = self.host.sidebar_state
        if state not in ("expanded", "compact") or not canvas.winfo_exists():
            return
        self._in_sync_nav = True
        try:
            canvas_h = canvas.winfo_height()
            if canvas_h <= 1:
                return
            container = self.adapter.expanded_container if state == "expanded" else self.adapter.compact_container
            req_h = max(1, container.winfo_reqheight())
            target_h = max(canvas_h, req_h)
            current_h = int(float(canvas.itemcget(self.host._nav_window, "height") or 0))
            if current_h != target_h:
                canvas.itemconfigure(self.host._nav_window, height=target_h)
            bbox = canvas.bbox(self.host._nav_window)
            if bbox:
                canvas.configure(scrollregion=bbox)
        except (tk.TclError, ValueError, TypeError):
            pass
        finally:
            self._in_sync_nav = False

    def sync_from_app(self):
        if self._closed:
            return self.host.sidebar_state
        desired = SidebarStateBridge.state_from_settings(self.app.settings)
        self.host.sidebar_user_state = desired
        suppressed = bool(self.app.compact_mode_active())
        self.host.set_sidebar_suppressed(suppressed)
        self._apply_outer_margins(self.host.sidebar_state)
        self._sync_insets()
        self.sync_nav_height()
        self._sync_toggle_button()
        self._sync_settings_button_accessibility()
        return self.host.sidebar_state

    def _focus_tree_when_hidden(self):
        tree = getattr(self.app, "tree", None)
        if self.host.sidebar_state == "hidden" and tree is not None:
            try:
                tree.focus_set()
            except tk.TclError:
                pass

    def toggle(self):
        if self.app.compact_mode_active():
            self.app.leave_compact_mode()
            if self.host.sidebar_state != "hidden":
                return self.host.sidebar_state
        result = self.host.toggle_sidebar()
        self._focus_tree_when_hidden()
        self._sync_toggle_button()
        self._sync_settings_button_accessibility()
        return result

    def toggle_visibility(self):
        target = SidebarStateBridge.toggle_visibility_target(self.app.settings)
        result = self.host.set_sidebar_state(target, persist=True)
        self._focus_tree_when_hidden()
        self._sync_toggle_button()
        self._sync_settings_button_accessibility()
        return result

    def toggle_narrow(self):
        target = SidebarStateBridge.toggle_narrow_target(self.app.settings)
        result = self.host.set_sidebar_state(target, persist=True)
        self._sync_toggle_button()
        self._sync_settings_button_accessibility()
        return result

    def set_theme(self, roles):
        if self._closed:
            return
        self.host.set_theme(roles)
        self._apply_outer_margins(self.host.sidebar_state)
        self._sync_insets()
        if self.host.sidebar_state == "compact" and getattr(self.app, "system_listbox", None) is not None:
            self.app.refresh_sidebar_rail()
        self.sync_nav_height()
        self._sync_toggle_button()
        self._sync_settings_button_accessibility()

    def set_language(self, translate=None):
        if self._closed:
            return
        self.host.set_labels(sidebar_labels(translate))
        if self.host.sidebar_state == "compact" and getattr(self.app, "system_listbox", None) is not None:
            self.app.refresh_sidebar_rail()
        self.sync_nav_height()
        self._sync_toggle_button()
        self._sync_settings_button_accessibility()

    def close(self):
        if self._closed:
            return
        self._closed = True
        try:
            ScrollRouter.for_widget(self.app.root).close()
        except tk.TclError:
            pass
        try:
            self.host.close()
        except tk.TclError:
            pass


def _build_listapp_nav_factory(app, counts, holder):
    def build_expanded(container):
        counts["expanded"] += 1
        app.sidebar_frame = app.register_theme_widget(tk.Frame(container, bg=app.theme["card"]), "card")
        return app.sidebar_frame

    def build_compact(container):
        counts["compact"] += 1
        app.sidebar_rail_frame = app.register_theme_widget(tk.Frame(container, bg=app.theme["card"]), "card")
        return app.sidebar_rail_frame

    def nav_factory(parent, host):
        return GlideNavigationAdapter(
            parent,
            host,
            expanded_factory=build_expanded,
            compact_factory=build_compact,
            on_state=lambda s: holder["ctrl"]._on_adapter_state(s) if "ctrl" in holder else None,
        )

    return nav_factory


class _SettingsButton(ShellButton):
    """Keep the original focus target when settings are opened by mouse."""

    def _press(self, _event=None):
        if self.enabled:
            self.pressed = True
            self._draw()


class _SettingsNavigationButton(_SettingsButton):
    """Align the settings icon and caption with the expanded navigation."""

    def __init__(self, parent, app, host):
        self.symbol_font = app.sidebar_symbol_font()
        self.symbol_shift = app.symbol_row_shift(SETTINGS_GLYPH) - SYSTEM_ICON_RISE
        super().__init__(parent, host.labels["settings"], host.on_settings, host.roles, variant="quiet",
                         size="small", font=app.sidebar_section_font(), text_anchor="w",
                         text_inset=SYSTEM_TEXT_INSET)

    def _surface(self, parent):
        if getattr(self, "enabled", False) and (self.hovered or self.pressed):
            return self.roles["hover"]
        return super()._surface(parent)

    def tooltip_text(self):
        available = self.winfo_width() - 2 * self.text_inset
        measured = tkfont.Font(root=self, font=self.font).measure(self.text)
        return self.text if measured > available else ""

    def _draw(self):
        super()._draw()
        height = max(self.winfo_height(), int(self.cget("height")))
        self.create_text(SYSTEM_ICON_WIDTH // 2, height // 2 + self.symbol_shift + int(self.pressed),
                         text=SETTINGS_GLYPH, fill=self.colours()[2], font=self.symbol_font,
                         tags=("settings_symbol",))


def _expanded_sidebar_padding(host):
    return max(0, int(host.sidebar.cget("pady")) - int(host.sidebar.cget("padx")))


def _settings_row_padding(host, inset):
    scrollbar = host.sidebar_scrollbar
    gutter = scrollbar.winfo_reqwidth() if scrollbar.winfo_manager() else 0
    return {"padx": (inset, inset + gutter), "pady": glide_design.SPACING[8]}


def _build_settings_button(parent, app, host):
    row_height = max(design_contract.value("control.button"), app.sidebar_row_font().metrics("linespace") + 8)
    gap = glide_design.SPACING[8]
    if host.sidebar_state == "compact":
        button = _SettingsButton(parent, SETTINGS_GLYPH, host.on_settings, host.roles, variant="quiet",
                             size="small", icon=True, font=app.sidebar_symbol_font(), width=row_height)
        button.pack(pady=gap)
    else:
        button = _SettingsNavigationButton(parent, app, host)
        button.pack(fill="x", **_settings_row_padding(host, _expanded_sidebar_padding(host)))
    button.configure(height=row_height)
    return button


def mount_listapp_workspace_host(app, *, translate=None):
    """Hängt ListApp-Navigation und Inhaltsfläche in den gemeinsamen WorkspaceHost."""
    holder = {}
    counts = {"expanded": 0, "compact": 0}

    def build_main_pane(area, _host):
        app._workspace_pane = app.register_theme_widget(area, "bg")
        return area

    host = WorkspaceHost(
        app.root,
        WorkspaceRegistry([Workspace("glide_main", "Glide", build_main_pane)]),
        app.theme,
        sidebar_state=SidebarStateBridge.state_from_settings(app.settings),
        on_settings=app.show_settings_dialog,
        settings_button_factory=lambda parent, host: _build_settings_button(parent, app, host),
        labels=sidebar_labels(translate),
        # Reserve one rail for nested folders, counts and the disclosure marker.
        sidebar_width=design_contract.value("width.nav_regular") + RAIL_WIDTH,
        compact_width=RAIL_WIDTH,
        sidebar_end_gap=glide_design.header_layout()["sidebar_end_gap"],
        toggle_in_actionbar=False,
        navigation_factory=_build_listapp_nav_factory(app, counts, holder),
        show_actionbar=False,
        show_status=False,
    )
    host.pack(fill="both", expand=True, padx=app.HOME_CARD_GAP, pady=app.HOME_CARD_GAP)
    app.register_theme_widget(host, "bg")
    adapter = host.navigation
    controller = ListAppWorkspaceController(app, host, adapter, counts)
    holder["ctrl"] = controller
    host.on_sidebar_state = controller._persist_state
    app.workspace_host = host
    app.shell = host
    app.sidebar_shell = host.sidebar
    app.sidebar_rail = adapter.compact_container
    host.show("glide_main")
    host.sidebar_canvas.bind("<Configure>", controller.sync_nav_height, add="+")
    host.sidebar_canvas.bind("<Configure>", lambda _event: controller._sync_insets(), add="+")
    adapter.compact_container.bind("<Configure>", controller.sync_nav_height, add="+")
    controller._on_adapter_state(host.sidebar_state)
    return controller


def compute_sidebar_topology_signature(app):
    return (
        tuple(
            (
                entry.get("id"),
                entry.get("title"),
                app.sidebar_parent(entry),
                bool(entry.get("archived")),
                bool(entry.get("pinned")),
                entry.get("color"),
                entry.get("icon"),
                str(app.sidebar_tree_for_entry(entry)),
                bool(entry.get("items")) if app.is_inbox_list(entry) else None,
                (len((entry.get("rich_note") or {}).get("text") or ""),
                 len((entry.get("rich_note") or {}).get("spans") or "")) if entry.get("rich_note") else None,
            )
            for entry in app.lists if isinstance(entry, dict)
        ),
        tuple(
            (
                folder.get("id"),
                folder.get("title"),
                folder.get("parent_id"),
                bool(folder.get("archived")),
                folder.get("color"),
                folder.get("icon"),
                str(app.sidebar_tree_for_folder(folder)),
            )
            for folder in app.folders if isinstance(folder, dict)
        ),
        (
            app.view_mode,
            app.active_list_id,
            app.active_folder_id,
            bool(app.settings.get("sidebar_secondary_expanded", False)),
            bool(app.sidebar_narrow()),
            tuple(app.settings.get("pinned_pages") or ()),
        ),
    )


def refresh_sidebar_after_save(app, changed_list_ids=None):
    """Aktualisiert bei reinen Punktänderungen nur die betroffenen Seitenleistenzeilen."""
    if (
        getattr(app, "_updating_sidebar", False)
        or "update_sidebar_list" in app.__dict__
        or "_update_sidebar_list" in app.__dict__
        or not hasattr(app, "sidebar_listbox")
        or not hasattr(app, "system_listbox")
        or not getattr(app, "sidebar_iid_to_row", None)
    ):
        return app.update_sidebar_list()
    if getattr(app, "_sidebar_topology_signature", None) != compute_sidebar_topology_signature(app):
        return app.update_sidebar_list()
    with app.render_pass():
        only_iids = None
        if changed_list_ids is not None:
            changed_set = {lid for lid in changed_list_ids if lid}
            affected_folders = set()
            folder_parent = {
                folder.get("id"): folder.get("parent_id")
                for folder in app.folders if isinstance(folder, dict) and folder.get("id")
            }
            for entry in app.lists:
                if isinstance(entry, dict) and entry.get("id") in changed_set:
                    fid = app.sidebar_parent(entry)
                    while fid and fid not in affected_folders:
                        affected_folders.add(fid)
                        fid = folder_parent.get(fid)
            dynamic_views = {
                app.PLAN_DAY_VIEW, app.LABELS_VIEW, "in_progress", "overdue",
                app.HISTORY_VIEW, app.PAGES_VIEW, app.TEMPLATE_VIEW, "trash",
            }
            only_iids = {
                iid for iid, (rtype, rid) in app.sidebar_iid_to_row.items()
                if (rtype == "list" and rid in changed_set)
                or (rtype == "folder" and rid in affected_folders)
                or (rtype == "view" and rid in dynamic_views)
            }
        refresh_sidebar_row_texts(app, only_iids=only_iids)
        if app.sidebar_narrow():
            app.refresh_sidebar_rail()
        app.sync_side_view()


def _sidebar_row_title_count(app, row, tree, system_tree, list_by_id):
    row_type, row_id = row
    depth = app.system_row_depth(row) if tree is system_tree else 0
    if row_type == "list":
        entry = list_by_id.get(row_id)
        if entry is None:
            return None
        title = str(entry.get("title") or glide_i18n.t("ui.refresh_sidebar_row_texts.my_list", "Meine Liste")).strip() or glide_i18n.t("ui.refresh_sidebar_row_texts.my_list", "Meine Liste")
        count = (len(entry.get("attachments") or []) if app.is_gallery_list(entry)
                 else app.list_item_count(entry))
        if tree is not system_tree and entry.get("folder_id"):
            depth = app.folder_depth(entry.get("folder_id")) + 1
        return title, count, depth
    if row_type == "folder":
        folder = app.get_folder(row_id)
        if folder is None:
            return None
        title = str(folder.get("title") or glide_i18n.t("ui.kachel_boards.folder", "Ordner")).strip() or glide_i18n.t("ui.kachel_boards.folder", "Ordner")
        return title, app.folder_task_count(row_id), app.folder_depth(row_id)
    static_views = {
        "in_progress": (glide_i18n.t("ui.refresh_sidebar_row_texts.upcoming", "Demnächst"), app.count_due_tasks),
        app.PLAN_DAY_VIEW: (glide_i18n.t("menu.view.today", "Heute"), app.count_today_view),
        "overdue": (glide_i18n.t("ui.refresh_sidebar_row_texts.late", "Verspätet"), lambda: len(app.get_overdue_items(apply_filters=False))),
        app.HOME_VIEW: (glide_i18n.t("menu.view.home", "Startseite"), lambda: None),
        app.HISTORY_VIEW: (glide_i18n.t("menu.view.history", "Verlauf"), lambda: len(app.normalize_history_entries(app.history))),
        app.PAGES_VIEW: (glide_i18n.t("sidebar.pages", "Seiten"), lambda: len(app.page_entries())),
        app.TEMPLATE_VIEW: (glide_i18n.t("menu.view.templates", "Vorlagen"), lambda: len(getattr(app, "templates", []))),
        app.LABELS_VIEW: (glide_i18n.t("menu.view.labels", "Labels"), app.count_labelled_items),
        "trash": (glide_i18n.t("menu.view.trash", "Papierkorb"), lambda: len(app.trash)),
    }
    if row_type == "view" and row_id in static_views:
        title, fn = static_views[row_id]
        return title, fn(), depth
    return None


def refresh_sidebar_row_texts(app, event=None, *, only_iids=None):
    """Passt nur die Zeilentexte an eine geänderte Seitenleistenbreite an."""
    if getattr(app, "_updating_sidebar", False):
        return
    system_tree = getattr(app, "system_listbox", None)
    sidebar_tree = getattr(app, "sidebar_listbox", None)
    if system_tree is None or sidebar_tree is None:
        return
    app.sync_sidebar_count_columns()
    list_by_id = None
    for iid, row in list(app.sidebar_iid_to_row.items()):
        if only_iids is not None and iid not in only_iids:
            continue
        tree = app.get_sidebar_tree_for_iid(iid)
        if tree is None:
            continue
        if row[0] == "list" and list_by_id is None:
            list_by_id = {value.get("id"): value for value in app.lists if isinstance(value, dict)}
        resolved = _sidebar_row_title_count(app, row, tree, system_tree, list_by_id)
        if resolved is None:
            continue
        title, count, depth = resolved
        try:
            images = tree.tk.splitlist(tree.item(iid, "image"))
            image_width = int(tree.tk.call("image", "width", images[0])) if images else 0
            tree.item(
                iid,
                text=app.sidebar_row_text(
                    app.sidebar_display_title(title), count, tree=tree, depth=depth,
                    image_width=image_width
                ),
                values=(app.sidebar_row_icon(row), f"({count})" if count is not None else ""),
            )
            if tree is system_tree:
                tree.set(iid, "title", tree.item(iid, "text"))
        except tk.TclError:
            continue
