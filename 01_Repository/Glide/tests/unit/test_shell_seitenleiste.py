# SPDX-License-Identifier: MPL-2.0
"""T393: Seitenleistenvertrag, Scroll-Routing und Knopfträger der Glide Shell (0.15.0, D113).

Tk-freie Regeln (Zustandszyklus, Responsive, Migration, Radeinheiten) und mit
Tk, falls ein Display da ist: WorkspaceHost mit einem Umschalter, festem
Einstellungsfuß, Erhalt der aktiven Ansicht, Scroll über Kindwidgets und
ShellButton ohne Rechteck auf Nicht-Kartenflächen.

Aufruf: python3 -B -m unittest tests/unit/test_shell_seitenleiste.py
"""
import gc
import pathlib
import sys
import tkinter as tk
from tkinter import ttk
import unittest
import weakref

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src" / "glide"))

from glide_shell import color_roles  # noqa: E402
from glide_shell.controls import ShellButton, parent_surface  # noqa: E402
from glide_shell.workspaces import (  # noqa: E402
    SIDEBAR_STATES,
    ScrollRouter,
    WheelAccumulator,
    Workspace,
    WorkspaceHost,
    WorkspaceRegistry,
    effective_sidebar_state,
    migrate_sidebar_state,
    next_sidebar_state,
    sidebar_toggle_action,
    touchpad_vertical,
    wheel_units,
)


def wheel_down(widget):
    """Ein Raddreh nach unten in der Form, die die Plattform wirklich liefert."""
    system = widget.tk.call("tk", "windowingsystem")
    if system == "x11" and tk.TkVersion < 9:
        widget.event_generate("<Button-5>")
    else:
        # Windows und Tk 9 (auch X11) liefern <MouseWheel>; Aqua mit Tk 8.6 zählt Zeilen.
        widget.event_generate("<MouseWheel>", delta=-1 if system == "aqua" and tk.TkVersion < 9 else -120)


def wheel_up(widget):
    """Ein Raddreh nach oben in der Form, die die Plattform wirklich liefert."""
    system = widget.tk.call("tk", "windowingsystem")
    if system == "x11" and tk.TkVersion < 9:
        widget.event_generate("<Button-4>")
    else:
        widget.event_generate("<MouseWheel>", delta=1 if system == "aqua" and tk.TkVersion < 9 else 120)


class ZustandsRegeln(unittest.TestCase):
    def test_ein_umschalter_durchlaeuft_alle_drei_zustaende(self):
        self.assertEqual(SIDEBAR_STATES, ("expanded", "compact", "hidden"))
        zustand, folge = "expanded", []
        for _ in range(6):
            zustand = next_sidebar_state(zustand)
            folge.append(zustand)
        self.assertEqual(folge, ["compact", "hidden", "expanded"] * 2)
        self.assertEqual(next_sidebar_state("unbekannt"), "expanded")
        self.assertEqual([sidebar_toggle_action(z) for z in SIDEBAR_STATES], ["collapse", "hide", "show"])

    def test_responsive_verschmaelert_nur_und_ueberschreibt_die_wahl_nicht(self):
        self.assertEqual(effective_sidebar_state("expanded", 700, compact_below=760), "compact")
        self.assertEqual(effective_sidebar_state("expanded", 900, compact_below=760), "expanded")
        self.assertEqual(effective_sidebar_state("hidden", 700, compact_below=760), "hidden")
        self.assertEqual(effective_sidebar_state("compact", 1400, compact_below=760), "compact")
        self.assertEqual(effective_sidebar_state("expanded", 400, compact_below=760, hide_below=480), "hidden")
        self.assertEqual(effective_sidebar_state("expanded", None, compact_below=760), "expanded")

    def test_migration_der_bisherigen_zwei_schalter(self):
        self.assertEqual(migrate_sidebar_state(True, False), "expanded")
        self.assertEqual(migrate_sidebar_state(True, True), "compact")
        self.assertEqual(migrate_sidebar_state(False, True), "hidden")
        self.assertEqual(migrate_sidebar_state(False, False), "hidden")
        self.assertEqual(migrate_sidebar_state(False, False, stored="compact"), "compact")
        self.assertEqual(migrate_sidebar_state(True, False, stored="kaputt"), "expanded")

    def test_radeinheiten_je_plattform(self):
        self.assertEqual(wheel_units(4, 0, "x11", 8), -1.0)
        self.assertEqual(wheel_units(5, 0, "x11", 8), 1.0)
        self.assertEqual(wheel_units(None, -240, "win32", 8), 2.0)
        self.assertEqual(wheel_units(None, 1, "aqua", 8), -1.0)
        self.assertEqual(wheel_units(None, 60, "aqua", 9), -0.5)
        self.assertEqual(touchpad_vertical((7 << 16) | 0xFFF6), -10)
        acc = WheelAccumulator()
        self.assertEqual([acc.take(0.5) for _ in range(4)], [0, 1, 0, 1])


def _tk():
    try:
        root = tk.Tk()
    except tk.TclError as fehler:
        raise unittest.SkipTest(f"kein Display: {fehler}")
    root.withdraw()
    return root


class SeitenleisteMitTk(unittest.TestCase):
    def setUp(self):
        self.root = _tk()
        self.addCleanup(self.root.destroy)
        self.root.geometry("900x420")
        self.root.deiconify()
        self.gespeichert, self.einstellungen = [], []
        registry = WorkspaceRegistry([
            Workspace(f"w{i}", f"View {i}", lambda m, _h, i=i: tk.Label(m, text=f"view {i}"), icon=str(i))
            for i in range(20)
        ])
        self.host = WorkspaceHost(
            self.root, registry, color_roles.neutral_theme("light"),
            sidebar_state="expanded", on_sidebar_state=self.gespeichert.append,
            on_settings=lambda: self.einstellungen.append(1),
            labels={"settings": "Einstellungen"}, compact_below=760,
        )
        self.host.pack(fill="both", expand=True)
        self.host.show("w3")
        self.root.update()

    def test_fokus_zeigt_die_ganze_zeile_auch_am_ende(self):
        canvas = self.host.sidebar_canvas
        for height in range(410, 422):
            self.root.geometry(f"900x{height}")
            self.root.update()
            for key, start in (("w12", 0), ("w19", 0), ("w5", 1)):
                with self.subTest(height=height, key=key):
                    canvas.yview_moveto(start)
                    self.root.update()
                    button = self.host.nav_buttons[key]
                    button.event_generate("<FocusIn>")
                    self.root.update()
                    top = button.winfo_rooty() - canvas.winfo_rooty()
                    self.assertGreaterEqual(top, 0)
                    self.assertLessEqual(top + button.winfo_height(), canvas.winfo_height())

    def test_zyklus_persistenz_und_arbeitskontext(self):
        ansicht = self.host.view("w3")
        for erwartet in ("compact", "hidden", "expanded", "compact", "hidden", "expanded"):
            self.assertEqual(self.host.toggle_sidebar(), erwartet)
            self.root.update()
            self.assertEqual(self.host.current, "w3")
            self.assertIs(self.host.view("w3"), ansicht)
        self.assertEqual(self.gespeichert, ["compact", "hidden", "expanded"] * 2)
        self.assertTrue(self.host.sidebar_toggle.winfo_ismapped(), "toggle bleibt erreichbar")

    def test_nicht_gelisteter_arbeitsbereich_oeffnet_ohne_navigationszeile(self):
        registry = WorkspaceRegistry([
            Workspace("a", "A", lambda m, _h: tk.Label(m, text="a"), group="Main"),
            Workspace("detail", "Detail", lambda m, _h: tk.Label(m, text="d"), group="Hidden", listed=False),
            Workspace("b", "B", lambda m, _h: tk.Label(m, text="b"), group="Main"),
        ])
        host = WorkspaceHost(self.root, registry, color_roles.neutral_theme("light"))
        host.pack(fill="both", expand=True)
        self.assertEqual(list(host.nav_buttons), ["a", "b"])
        self.assertEqual(list(registry.groups()), ["Main"], "eine Gruppe ohne gelistete Einträge zeigt keine Überschrift")
        host.next()
        self.assertEqual(host.current, "a")
        host.show("detail")
        self.assertEqual(host.current, "detail")
        host.next()
        self.assertEqual(host.current, "a")
        host.show("detail")
        host.next(-1)
        self.assertEqual(host.current, "b")

    def test_gruppenueberschrift_liegt_auf_der_textachse_der_navigation(self):
        registry = WorkspaceRegistry([Workspace("a", "Übersicht", lambda m, _h: tk.Label(m), group="Bereiche")])
        host = WorkspaceHost(self.root, registry, color_roles.neutral_theme("light"))
        host.pack(fill="both", expand=True)
        self.root.update()
        heading = next(w for w in host.sidebar_nav.winfo_children() if isinstance(w, tk.Label))
        self.assertEqual(sum(int(str(heading.cget(key))) for key in ("bd", "padx", "highlightthickness")), 0)
        button = host.nav_buttons["a"]
        text = next(item for item in button.find_all() if button.type(item) == "text")
        self.assertEqual(heading.winfo_rootx(), button.winfo_rootx() + button.coords(text)[0])

    def test_arbeitsbereich_mit_eigenem_seitenfeld_blendet_die_leiste_aus(self):
        registry = WorkspaceRegistry([
            Workspace("a", "A", lambda m, _h: tk.Label(m, text="a")),
            Workspace("b", "B", lambda m, _h: tk.Label(m, text="b"), sidebar=False),
        ])
        host = WorkspaceHost(self.root, registry, color_roles.neutral_theme("light"), compact_below=0)
        host.pack(fill="both", expand=True)
        host.show("a")
        self.root.update()
        self.assertTrue(host.sidebar.winfo_ismapped())
        host.show("b")
        self.root.update()
        self.assertFalse(host.sidebar.winfo_ismapped())
        self.assertFalse(host.sidebar_applies())
        self.assertEqual(host.sidebar_user_state, "expanded", "die Nutzerwahl bleibt unberührt")
        gespeichert = []
        host.on_sidebar_state = gespeichert.append
        host.set_sidebar_state("compact")
        host.toggle_sidebar()
        self.root.update()
        self.assertFalse(host.sidebar.winfo_ismapped())
        self.assertEqual((host.sidebar_user_state, gespeichert), ("expanded", []), "Umschalten im Panel-Bereich ist wirkungslos")
        umschalter = host.make_sidebar_toggle(self.root)
        host.show("a")
        self.root.update()
        self.assertTrue(host.sidebar.winfo_ismapped())
        self.assertTrue(host.sidebar_canvas.winfo_ismapped())
        self.assertTrue(host.sidebar_nav.winfo_ismapped())
        self.assertTrue(host.nav_buttons["a"].winfo_ismapped())
        self.assertEqual(host.sidebar_state, "expanded", "Rückwechsel stellt die bisherige Konfiguration wieder her")
        self.assertTrue(umschalter.enabled)
        host.show("b")
        self.assertFalse(umschalter.enabled)
        # Fokus auf einem Leistenknopf wandert beim Wechsel in den Panel-Bereich nicht auf einen versteckten Knopf.
        host.show("a")
        self.root.update()
        host.nav_buttons["a"].focus_force()
        self.root.update()
        host.show("b")
        self.root.update()
        fokus = self.root.focus_get()
        self.assertFalse(fokus is not None and str(fokus).startswith(str(host.sidebar) + "."))
        host.destroy()

    def test_umschalter_bleibt_im_zustand_hidden_sichtbar(self):
        self.host.set_sidebar_state("hidden")
        self.root.update()
        self.assertFalse(self.host.sidebar.winfo_ismapped())
        self.assertTrue(self.host.sidebar_toggle.winfo_ismapped())
        self.host.sidebar_toggle.invoke()
        self.root.update()
        self.assertEqual(self.host.sidebar_state, "expanded")

    def test_einstellungsfuss_fest_unten_auch_wenn_die_navigation_scrollt(self):
        self.root.geometry("900x260")
        self.root.update()
        fuss = self.host.settings_button
        self.assertIsNotNone(fuss)
        unten = self.host.sidebar.winfo_rooty() + self.host.sidebar.winfo_height()
        self.assertLessEqual(fuss.winfo_rooty() + fuss.winfo_height(), unten)
        self.assertGreater(fuss.winfo_rooty(), unten - 60)
        canvas = self.host.sidebar_canvas
        self.assertLess(canvas.yview()[1], 1.0, "20 Einträge passen nicht in 260 px")
        vorher = fuss.winfo_rooty()
        wheel_down(self.host.nav_buttons["w5"])
        self.root.update()
        self.assertGreater(canvas.yview()[0], 0.0, "Rad über einem Navigationsknopf scrollt die Mitte")
        self.assertEqual(fuss.winfo_rooty(), vorher, "der Fuß scrollt nicht mit")
        fuss.invoke()
        self.assertEqual(self.einstellungen, [1])

    def test_kompakt_zeigt_zahnrad_und_symbole(self):
        self.host.set_sidebar_state("compact")
        self.root.update()
        self.assertEqual(self.host.settings_button.text, "⚙")
        self.assertTrue(self.host.settings_button.icon)
        self.assertEqual(self.host.nav_buttons["w3"].text, "3")
        self.assertEqual(self.host.nav_buttons["w3"].variant, "primary")
        self.host.set_sidebar_state("hidden")
        self.root.update()
        self.assertFalse(self.host.settings_button.winfo_ismapped())

    def test_responsive_trennt_wahl_und_darstellung(self):
        self.assertEqual(self.host.set_available_width(700), "compact")
        self.assertEqual(self.host.sidebar_user_state, "expanded")
        self.assertEqual(self.gespeichert, [], "automatischer Umbruch speichert nichts")
        self.assertEqual(self.host.set_available_width(1200), "expanded")

    def test_theme_wechsel_und_knopftraeger(self):
        self.host.set_theme(color_roles.neutral_theme("dark"))
        self.root.update()
        for knopf in (self.host.sidebar_toggle, self.host.settings_button, self.host.nav_buttons["w1"]):
            self.assertEqual(str(knopf.cget("bg")), parent_surface(knopf.master), knopf)

    def test_suppressed_verdeckt_leiste_ueber_alle_wege_ohne_praeferenzverlust(self):
        self.host.set_sidebar_state("compact")
        self.root.update()
        self.gespeichert.clear()
        self.host.set_sidebar_suppressed(True)
        self.root.update()
        self.assertEqual(self.host.sidebar_state, "hidden")
        self.assertFalse(self.host.sidebar.winfo_ismapped())
        self.assertFalse(self.host.sidebar_toggle.enabled)

        # Weder Show noch Resize, Theme, Labels oder Toggle blenden eine unterdrückte Leiste wieder ein.
        self.host.show("w4")
        self.host.set_available_width(1200)
        self.host.set_theme(color_roles.neutral_theme("dark"))
        self.host.set_labels({"settings": "Preferences"})
        self.host.toggle_sidebar()
        self.root.update()
        self.assertEqual(self.host.sidebar_state, "hidden")
        self.assertFalse(self.host.sidebar.winfo_ismapped())
        self.assertEqual(self.host.sidebar_user_state, "compact")
        self.assertEqual(self.gespeichert, [])

        self.host.set_sidebar_suppressed(False)
        self.root.update()
        self.assertEqual(self.host.sidebar_state, "compact")
        self.assertTrue(self.host.sidebar.winfo_ismapped())
        self.assertTrue(self.host.sidebar_toggle.enabled)
        self.assertEqual(self.host.settings_button.text, "⚙")
        self.assertEqual(str(self.host.nav_buttons["w4"].cget("bg")), parent_surface(self.host.sidebar_nav))


class KnopfTraeger(unittest.TestCase):
    def test_shellbutton_uebernimmt_die_elternflaeche(self):
        root = _tk()
        self.addCleanup(root.destroy)
        roles = color_roles.neutral_theme("light")
        rahmen = tk.Frame(root, bg="#123456")
        knopf = ShellButton(rahmen, "Go", lambda: None, roles)
        self.assertEqual(str(knopf.cget("bg")), "#123456")
        self.assertNotEqual(str(knopf.cget("bg")), roles["card"])
        rahmen.configure(bg="#654321")
        knopf.set_theme(roles)
        self.assertEqual(str(knopf.cget("bg")), "#654321")


class ScrollRouterMitTk(unittest.TestCase):
    def test_spaete_kinder_verschachtelter_text_und_abbau(self):
        root = _tk()
        self.addCleanup(root.destroy)
        root.geometry("300x200")
        root.deiconify()
        canvas = tk.Canvas(root, yscrollincrement=10, scrollregion=(0, 0, 300, 2000))
        canvas.pack(fill="both", expand=True)
        inhalt = tk.Frame(canvas, height=2000, width=300)
        canvas.create_window(0, 0, window=inhalt, anchor="nw")
        router = ScrollRouter.for_widget(canvas)
        router.register(canvas)
        root.update()
        spaet = tk.Label(inhalt, text="later")
        spaet.place(x=5, y=5)
        root.update()
        wheel_down(spaet)
        root.update_idletasks()
        self.assertGreater(canvas.yview()[0], 0.0)
        canvas.yview_moveto(0)
        text = tk.Text(inhalt, height=3)
        text.insert("1.0", "\n".join(map(str, range(100))))
        text.place(x=0, y=40, width=200, height=50)
        root.update()
        wheel_down(text)
        root.update_idletasks()
        self.assertGreater(text.yview()[0], 0.0)
        self.assertEqual(canvas.yview()[0], 0.0, "ein Raddreh bewegt nur einen Bereich")
        canvas.destroy()
        self.assertEqual(router.areas(), [])
        router.close()
        self.assertEqual(root.bind("<MouseWheel>").strip(), "")

    def test_geschlossene_fenster_werden_vollstaendig_freigegeben(self):
        """Tk 8.6 lehnt `<TouchpadScroll>` ab; der Versuch darf kein Tcl-Kommando hinterlassen."""
        root = _tk()
        self.addCleanup(root.destroy)

        def kommandos():
            return set(root.tk.splitlist(root.tk.call("info", "commands")))

        def zyklus(vorher_schliessen):
            fenster = tk.Toplevel(root)
            text = tk.Text(fenster)
            text.pack()
            router = ScrollRouter.for_widget(fenster)
            router.register(text)
            root.update()
            if vorher_schliessen:
                router.close()
            verweise = weakref.ref(fenster), weakref.ref(router)
            fenster.destroy()
            return verweise

        for vorher_schliessen in (False, True):
            with self.subTest(vorher_schliessen=vorher_schliessen):
                zyklus(vorher_schliessen)
                gc.collect()
                vorher = kommandos()
                verweise = [v for _ in range(5) for v in zyklus(vorher_schliessen)]
                gc.collect()
                self.assertEqual(sorted(kommandos() - vorher), [], "verbliebene Tcl-Kommandos")
                self.assertEqual(sum(v() is not None for v in verweise), 0, "gehaltene Fenster oder Router")

    def test_touchpad_ist_genau_bei_unterstuetzung_gebunden(self):
        root = _tk()
        self.addCleanup(root.destroy)
        router = ScrollRouter(root)
        self.addCleanup(router.close)
        erwartet = {"<MouseWheel>", "<Button-4>", "<Button-5>"}
        if tk.TkVersion >= 9:
            erwartet.add("<TouchpadScroll>")
        self.assertEqual({folge for folge, _ in router._probe_bindings}, erwartet)
        self.assertEqual({folge for folge, _ in router._bindings} - {"<Map>", "<Enter>", "<FocusIn>"}, erwartet)

    def test_bindtags_eigene_bindung_und_verschachtelte_kinder(self):
        root = _tk()
        self.addCleanup(root.destroy)
        root.geometry("320x220")
        root.deiconify()
        outer = tk.Canvas(root, yscrollincrement=10, scrollregion=(0, 0, 320, 2000))
        outer.pack(fill="both", expand=True)
        inner = tk.Frame(outer, height=200, width=280)
        outer.create_window(0, 0, window=inner, anchor="nw")
        child = tk.Label(inner, text="inside")
        child.pack(padx=10, pady=10)
        deep = tk.Frame(inner)
        deep.pack()
        grandchild = tk.Label(deep, text="deep")
        grandchild.pack()
        inner_events = []
        inner.bind("<MouseWheel>", lambda _e: (inner_events.append(1), "break")[1])
        inner.bind("<Button-4>", lambda _e: (inner_events.append(1), "break")[1])
        inner.bind("<Button-5>", lambda _e: (inner_events.append(1), "break")[1])
        router = ScrollRouter.for_widget(outer)
        router.register(outer)
        root.update()

        # 1) Kind und tieferer Nachfahre ohne Eltern-Bindtag: outer scrollt, kein Verschlucken (R03)
        wheel_down(child)
        root.update_idletasks()
        self.assertGreater(outer.yview()[0], 0.0, "Kind ohne eigene Bindung scrollt äußeren Bereich")
        self.assertEqual(inner_events, [])

        outer.yview_moveto(0)
        wheel_down(grandchild)
        root.update_idletasks()
        self.assertGreater(outer.yview()[0], 0.0, "tieferer Nachfahre scrollt äußeren Bereich")

        # 2) Direktes Ereignis auf inner mit eigener Bindung: Handler genau 1x, outer bleibt bei 0.0
        outer.yview_moveto(0)
        wheel_down(inner)
        root.update_idletasks()
        self.assertEqual(len(inner_events), 1)
        self.assertEqual(outer.yview()[0], 0.0)

        # 3) Explizites Eltern-Bindtag ohne "break": Handler genau 1x, outer bleibt ebenfalls bei 0.0
        no_break = tk.Frame(outer, height=60, width=260)
        outer.create_window(0, 120, window=no_break, anchor="nw")
        nb_child = tk.Label(no_break, text="tag-child")
        nb_child.pack()
        nb_hits = []
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            no_break.bind(seq, lambda _e: nb_hits.append(1))
        tags = list(nb_child.bindtags())
        nb_child.bindtags((tags[0], str(no_break), *tags[1:]))
        outer.yview_moveto(0)
        root.update()
        wheel_down(nb_child)
        root.update_idletasks()
        self.assertEqual(len(nb_hits), 1)
        self.assertEqual(outer.yview()[0], 0.0)

        # 4) Horizontale Touchpad-Geste scrollt unter Tk 9 nicht vertikal
        if tk.TkVersion >= 9:
            outer.yview_moveto(0)
            outer.event_generate("<TouchpadScroll>", delta=(40 << 16) | 0)
            root.update_idletasks()
            self.assertEqual(outer.yview()[0], 0.0)
        router.close()

    def test_r07_grenzuebergang_nativer_scrollbereich_ohne_doppelscrollen(self):
        root = _tk()
        self.addCleanup(root.destroy)
        root.geometry("420x320")
        root.deiconify()
        outer = tk.Canvas(root, yscrollincrement=10, scrollregion=(0, 0, 420, 3000))
        outer.pack(fill="both", expand=True)
        holder = tk.Frame(outer, width=380, height=280)
        outer.create_window(0, 0, window=holder, anchor="nw")
        txt = tk.Text(holder, height=5, width=28)
        tree = ttk.Treeview(holder, height=4)
        lb = tk.Listbox(holder, height=4)
        for i in range(60):
            txt.insert("end", f"Zeile {i}\n")
            tree.insert("", "end", text=f"Knoten {i}")
            lb.insert("end", f"Eintrag {i}")
        txt.pack(pady=4)
        tree.pack(pady=4)
        lb.pack(pady=4)
        router = ScrollRouter.for_widget(outer)
        router.register(outer)
        root.update()

        # 1) Text 1 Einheit vor Ende: erst Text bis 1.0 (outer bleibt 0.0), danach Weitergabe an outer
        txt.yview_moveto(1.0)
        txt.yview_scroll(-1, "units")
        outer.yview_moveto(0)
        root.update()
        self.assertLess(txt.yview()[1], 1.0)
        wheel_down(txt)
        root.update_idletasks()
        self.assertEqual(txt.yview()[1], 1.0)
        self.assertEqual(outer.yview()[0], 0.0, "R07: ein Radereignis bis zur Grenze bewegt outer nicht mit")
        wheel_down(txt)
        root.update_idletasks()
        self.assertGreater(outer.yview()[0], 0.0, "Folgeereignis an der erreichten Grenze wird an outer weitergereicht")

        # 2) Gegenrichtung oben: Text 1 Einheit unter 0.0 -> erst Text bis 0.0, Folgeereignis scrollt outer hoch
        outer.yview_moveto(0.4)
        outer_mid = outer.yview()[0]
        txt.yview_moveto(0.0)
        txt.yview_scroll(1, "units")
        root.update()
        self.assertGreater(txt.yview()[0], 0.0)
        wheel_up(txt)
        root.update_idletasks()
        self.assertEqual(txt.yview()[0], 0.0)
        self.assertEqual(outer.yview()[0], outer_mid)
        wheel_up(txt)
        root.update_idletasks()
        self.assertLess(outer.yview()[0], outer_mid)

        # 3) Treeview und Listbox an der unteren Grenze (ohne Doppelscrollen beim letzten Schritt)
        for native in (tree, lb):
            native.yview_moveto(1.0)
            native.yview_scroll(-1, "units")
            outer.yview_moveto(0)
            root.update()
            if native.yview()[1] < 1.0:
                wheel_down(native)
                root.update_idletasks()
                self.assertEqual(native.yview()[1], 1.0)
                self.assertEqual(outer.yview()[0], 0.0, native.winfo_class())
                wheel_down(native)
                root.update_idletasks()
                self.assertGreater(outer.yview()[0], 0.0, native.winfo_class())

        # 4) Eigene Bindung mit und ohne "break" auf Text bleiben intakt; ohne Klassenbindung direkte Weitergabe
        custom_txt = tk.Text(holder, height=4, width=24)
        for i in range(40):
            custom_txt.insert("end", f"Custom {i}\n")
        custom_txt.pack(pady=4)
        custom_hits = []
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            custom_txt.bind(seq, lambda _e: custom_hits.append(1))
        outer.yview_moveto(0)
        root.update()
        wheel_down(custom_txt)
        root.update_idletasks()
        self.assertEqual(len(custom_hits), 1)
        self.assertEqual(outer.yview()[0], 0.0)

        naked_txt = tk.Text(holder, height=3, width=24)
        for i in range(40):
            naked_txt.insert("end", f"Naked {i}\n")
        naked_txt.bindtags((str(naked_txt), str(root), "all"))
        naked_txt.pack(pady=4)
        outer.yview_moveto(0)
        root.update()
        wheel_down(naked_txt)
        root.update_idletasks()
        self.assertGreater(outer.yview()[0], 0.0)

        # 5) Tk 9 TouchpadScroll an der Grenze + horizontal bleibt richtungsgetreu
        if tk.TkVersion >= 9:
            txt.yview_moveto(1.0)
            txt.yview_scroll(-1, "units")
            outer.yview_moveto(0)
            root.update()
            txt.event_generate("<TouchpadScroll>", delta=(-20 & 0xFFFF))
            root.update_idletasks()
            self.assertEqual(txt.yview()[1], 1.0)
            self.assertEqual(outer.yview()[0], 0.0)
            txt.event_generate("<TouchpadScroll>", delta=(-40 & 0xFFFF))
            root.update_idletasks()
            self.assertGreater(outer.yview()[0], 0.0)
            outer_pos = outer.yview()[0]
            txt.event_generate("<TouchpadScroll>", delta=(48 << 16) | 0)
            root.update_idletasks()
            self.assertEqual(outer.yview()[0], outer_pos)

        probe_tag = router._probe_tag
        router.close()
        self.assertNotIn(probe_tag, txt.bindtags())
        self.assertEqual(root.bind("<MouseWheel>").strip(), "")


class ExterneNavigation(unittest.TestCase):
    def test_navigation_factory_erhaelt_widgets_und_empfaengt_lebenszyklus(self):
        root = _tk()
        self.addCleanup(root.destroy)
        root.geometry("900x420")
        root.deiconify()
        calls = {"builds": 0, "states": [], "themes": 0, "labels": [], "shows": [], "closed": 0}
        created_widget = {}

        class NavAdapter:
            def __init__(self, parent, _host):
                calls["builds"] += 1
                self.widget = tk.Frame(parent, bg=color_roles.neutral_theme("light")["card"])
                self.label = tk.Label(self.widget, text="Tree")
                self.label.pack(fill="x")
                created_widget["frame"] = self.widget
                created_widget["label"] = self.label

            def on_sidebar_state(self, state):
                calls["states"].append(state)

            def set_theme(self, _roles):
                calls["themes"] += 1

            def set_labels(self, labels):
                calls["labels"].append(dict(labels))

            def on_show_workspace(self, workspace_id):
                calls["shows"].append(workspace_id)

            def on_close(self):
                calls["closed"] += 1

        registry = WorkspaceRegistry([
            Workspace("a", "Area A", lambda m, _h: tk.Label(m, text="A")),
            Workspace("b", "Area B", lambda m, _h: tk.Label(m, text="B")),
            Workspace("panel", "Panel", lambda m, _h: tk.Label(m, text="P"), sidebar=False),
        ])
        host = WorkspaceHost(
            root, registry, color_roles.neutral_theme("light"),
            navigation_factory=NavAdapter, show_actionbar=False, show_status=False,
            on_settings=lambda: None,
        )
        host.pack(fill="both", expand=True)
        host.show("a")
        root.update()
        self.assertFalse(host.actionbar.winfo_ismapped())
        self.assertFalse(host.status.winfo_ismapped())
        self.assertIs(host.area.master, host)
        self.assertTrue(created_widget["frame"].winfo_ismapped())
        self.assertEqual(calls["builds"], 1)
        frame_id = created_widget["frame"].winfo_id()
        label_id = created_widget["label"].winfo_id()

        # R01: expanded -> Workspace(sidebar=False) -> expanded stellt externe Navigation wieder dar
        host.show("panel")
        root.update()
        self.assertFalse(host.sidebar.winfo_ismapped())
        self.assertEqual(calls["states"][-1], "hidden")
        host.show("a")
        root.update()
        self.assertTrue(host.sidebar.winfo_ismapped())
        self.assertEqual(calls["states"][-1], "expanded")
        self.assertTrue(created_widget["frame"].winfo_ismapped())
        self.assertTrue(created_widget["label"].winfo_ismapped())

        # R01: compact -> Workspace(sidebar=False) -> compact stellt kompakte Navigation wieder her
        host.set_sidebar_state("compact")
        root.update()
        self.assertEqual(calls["states"][-1], "compact")
        host.show("panel")
        root.update()
        self.assertFalse(host.sidebar.winfo_ismapped())
        host.show("a")
        root.update()
        self.assertTrue(host.sidebar.winfo_ismapped())
        self.assertEqual(calls["states"][-1], "compact")
        self.assertTrue(created_widget["frame"].winfo_ismapped())

        # R02: Fehlgeschlagener on_sidebar_state-Callback bricht Zustandswechsel ab
        host.on_sidebar_state = lambda _s: False
        host.set_sidebar_state("expanded")
        root.update()
        self.assertEqual((host.sidebar_user_state, host.sidebar_state), ("compact", "compact"))
        host.on_sidebar_state = None

        host.set_sidebar_state("hidden")
        host.set_sidebar_state("expanded")
        host.set_theme(color_roles.neutral_theme("dark"))
        host.set_labels({"settings": "Einstellungen", "collapse": "Einklappen"})
        host.show("b")
        root.update()

        self.assertEqual(calls["builds"], 1, "externe Navigation wird beim Zustands-/Themewechsel nicht neu gebaut")
        self.assertEqual(created_widget["frame"].winfo_id(), frame_id)
        self.assertEqual(created_widget["label"].winfo_id(), label_id)
        self.assertTrue(created_widget["frame"].winfo_exists())
        self.assertEqual(calls["themes"], 1)
        self.assertEqual(calls["labels"][-1]["settings"], "Einstellungen")
        self.assertEqual(calls["shows"][-1], "b")
        self.assertIn("compact", calls["states"])
        self.assertIn("hidden", calls["states"])
        self.assertEqual(host.settings_button.text.strip().endswith("Einstellungen"), True)
        host.close()
        self.assertEqual(calls["closed"], 1)

    def test_direkter_inhaltsbereich_ohne_actionbar_und_status(self):
        root = _tk()
        self.addCleanup(root.destroy)
        lifecycle = {"show": 0, "hide": 0, "close": 0}
        reg = WorkspaceRegistry([
            Workspace("main", "Main", lambda m, _h: m),
            Workspace("other", "Other", lambda m, _h: tk.Label(m, text="O")),
        ])
        host = WorkspaceHost(
            root, reg, color_roles.neutral_theme("light"),
            show_actionbar=False, show_status=False,
        )
        host.pack(fill="both", expand=True)
        main_pane = host.show("main")
        self.assertIs(main_pane, host.area)
        self.assertIs(host.area.master, host)
        host.area.on_show = lambda: lifecycle.__setitem__("show", lifecycle["show"] + 1)
        host.area.on_hide = lambda: lifecycle.__setitem__("hide", lifecycle["hide"] + 1)
        host.area.on_close = lambda: lifecycle.__setitem__("close", lifecycle["close"] + 1)
        host.set_status("Bereit")
        host.toggle_sidebar()
        host.toggle_sidebar()
        host.toggle_sidebar()
        host.set_theme(color_roles.neutral_theme("dark"))
        host.show("other")
        root.update()
        self.assertTrue(host.area.winfo_exists())
        self.assertEqual(lifecycle["hide"], 1)
        host.close()
        self.assertEqual(lifecycle["close"], 1)
        self.assertTrue(host.area.winfo_exists())

    def test_unterdrueckung_und_canvas_map_stellen_navigation_wieder_her(self):
        root = _tk()
        self.addCleanup(root.destroy)
        root.geometry("900x420")
        root.deiconify()
        reg = WorkspaceRegistry([
            Workspace("main", "Main", lambda m, _h: tk.Frame(m)),
            Workspace("other", "Other", lambda m, _h: tk.Frame(m)),
        ])
        inner = {}

        def nav_factory(parent, _host):
            frame = tk.Frame(parent)
            lbl = tk.Label(frame, text="Nav")
            lbl.pack(fill="x")
            inner["frame"] = frame
            inner["label"] = lbl
            return frame

        host = WorkspaceHost(root, reg, color_roles.neutral_theme("light"), navigation_factory=nav_factory)
        host.pack(fill="both", expand=True)
        host.show("main")
        root.update()
        self.assertTrue(bool(host.sidebar_canvas.bind("<Map>")))
        self.assertTrue(host.sidebar_nav.winfo_ismapped())
        self.assertTrue(inner["frame"].winfo_ismapped())

        host.set_sidebar_suppressed(True)
        root.update()
        self.assertFalse(host.sidebar.winfo_ismapped())
        self.assertFalse(host.sidebar_nav.winfo_ismapped())

        host.set_sidebar_suppressed(False)
        root.update()
        self.assertTrue(host.sidebar.winfo_ismapped())
        self.assertTrue(host.sidebar_canvas.winfo_ismapped())
        self.assertTrue(host.sidebar_nav.winfo_ismapped())
        self.assertTrue(inner["frame"].winfo_ismapped())
        self.assertTrue(inner["label"].winfo_ismapped())

        # Auch ein manuell unterdrücktes Canvas-Fenster wird über _restore_nav_map wieder gemappt.
        host.sidebar_canvas.itemconfigure(host._nav_window, state="hidden")
        root.update()
        host._restore_nav_map()
        host.sidebar_canvas.itemconfigure(host._nav_window, state="normal")
        root.update()
        self.assertTrue(host.sidebar_nav.winfo_ismapped())
        self.assertTrue(inner["frame"].winfo_ismapped())
        host.close()


if __name__ == "__main__":
    unittest.main()
