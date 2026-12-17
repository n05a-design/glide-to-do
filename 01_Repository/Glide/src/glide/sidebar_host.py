# SPDX-License-Identifier: MPL-2.0
"""G6.2 (D113, Variante A): Glide-Adapter für WorkspaceHost und Seitenleistenzustände.

Trennt die fachliche Seitenleistensteuerung von der neutralen Shell-Mechanik:
- `SidebarStateBridge` (Tk-frei): verlustfreie Abbildung zwischen
  `sidebar_visible`/`sidebar_narrow` und den drei Shell-Zuständen
  (`expanded`, `compact`, `hidden`), inklusive Rollback bei Speicherfehler.
- `GlideNavigationAdapter`: langlebiger Navigationsadapter für
  `WorkspaceHost(..., navigation_factory=...)`, der erweiterte und kompakte
  Inhalte beim Zustands-, Theme- und Sprachwechsel ohne Widget-Zerstörung hält.
- `build_g62_workspace_prototype`: abgegrenzter, noch nicht produktiv in
  `ListApp` aktivierter Integrationsprototyp (wartet auf M1-Abschluss).
"""
from __future__ import annotations

import tkinter as tk

from glide_shell.workspaces import (
    SIDEBAR_STATES,
    WorkspaceHost,
    WorkspaceRegistry,
    effective_sidebar_state,
    migrate_sidebar_state,
)

_MISSING = object()
_DEFAULT_LABELS = {
    "collapse": "Seitenleiste schmal",
    "hide": "Seitenleiste ausblenden",
    "show": "Seitenleiste einblenden",
    "settings": "Einstellungen",
}


def sidebar_labels(translate=None):
    """Lokalisierte Beschriftungen für Umschalter und Einstellungsfuß."""
    if translate is None:
        return dict(_DEFAULT_LABELS)
    return {
        "collapse": translate("ui.menubar_structure.narrow_sidebar", _DEFAULT_LABELS["collapse"]),
        "hide": translate("menu.view.sidebar", _DEFAULT_LABELS["hide"]),
        "show": translate("menu.view.sidebar", _DEFAULT_LABELS["show"]),
        "settings": translate("settings.title", _DEFAULT_LABELS["settings"]),
    }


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
                 on_theme=None, on_labels=None, on_show=None, on_close=None):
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
            return
        if state == "compact":
            self.expanded_container.pack_forget()
            if not self.compact_container.winfo_manager():
                self.compact_container.pack(fill="both", expand=True)
            return
        self.expanded_container.pack_forget()
        self.compact_container.pack_forget()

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
        return SidebarStateBridge.effective_state(
            self.host.sidebar_user_state,
            width=self.host._available_width,
            compact_below=self.host.compact_below,
            hide_below=self.host.hide_below,
            compact_window=self.compact_window,
            workspace_sidebar=self.host.sidebar_applies(),
        )

    def set_state(self, target_state, persist=True):
        if target_state not in SIDEBAR_STATES:
            raise ValueError(f"unknown sidebar state {target_state!r}")
        if not self.host.sidebar_applies():
            return self.state
        self.host.set_sidebar_state(target_state, persist=persist)
        if self.compact_window:
            self._apply_compact_hide()
        return self.state

    def toggle(self):
        self.host.toggle_sidebar()
        if self.compact_window:
            self._apply_compact_hide()
        return self.state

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
        self.host.set_available_width(width)
        if self.compact_window:
            self._apply_compact_hide()
        return self.state

    def set_compact_window(self, active):
        self.compact_window = bool(active)
        if self.compact_window:
            self._apply_compact_hide()
        else:
            self.host._apply_sidebar()
        return self.state

    def _apply_compact_hide(self):
        fokus = self.host.focus_get() if self.host.winfo_exists() else None
        self.host.sidebar.pack_forget()
        if self.host.navigation is not None:
            self.host.navigation.on_sidebar_state("hidden")
            self.host._nav_state = "hidden"
        if fokus is not None and (str(fokus) == str(self.host.sidebar) or str(fokus).startswith(str(self.host.sidebar) + ".")):
            ziel = next((k for k in self.host._toggles if k.winfo_ismapped() and self.host.sidebar_applies()), self.host.area)
            ziel.focus_set()

    def set_theme(self, roles):
        self.host.set_theme(roles)
        if self.compact_window:
            self._apply_compact_hide()

    def set_language(self, translate=None):
        self.host.set_labels(sidebar_labels(translate))
        if self.compact_window:
            self._apply_compact_hide()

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
