# SPDX-License-Identifier: MPL-2.0
"""T393: Seitenleistenvertrag, Scroll-Routing und Knopfträger der Glide Shell (0.15.0, D113).

Tk-freie Regeln (Zustandszyklus, Responsive, Migration, Radeinheiten) und mit
Tk, falls ein Display da ist: WorkspaceHost mit einem Umschalter, festem
Einstellungsfuß, Erhalt der aktiven Ansicht, Scroll über Kindwidgets und
ShellButton ohne Rechteck auf Nicht-Kartenflächen.

Aufruf: python3 -B -m unittest tests/unit/test_shell_seitenleiste.py
"""
import pathlib
import sys
import tkinter as tk
import unittest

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

    def test_zyklus_persistenz_und_arbeitskontext(self):
        ansicht = self.host.view("w3")
        for erwartet in ("compact", "hidden", "expanded", "compact", "hidden", "expanded"):
            self.assertEqual(self.host.toggle_sidebar(), erwartet)
            self.root.update()
            self.assertEqual(self.host.current, "w3")
            self.assertIs(self.host.view("w3"), ansicht)
        self.assertEqual(self.gespeichert, ["compact", "hidden", "expanded"] * 2)
        self.assertTrue(self.host.sidebar_toggle.winfo_ismapped(), "toggle bleibt erreichbar")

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


if __name__ == "__main__":
    unittest.main()
