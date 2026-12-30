# SPDX-License-Identifier: MPL-2.0
"""Fremder Host ohne Glide: eigene Tokens/Farben, Multi-Span, Themen- und Sprachwechsel, Galerie, Konformität, Abbau."""
import sys, tkinter as tk
import glide_bento as b
assert not any(m in sys.modules for m in ("app", "ui_design", "i18n", "planning")), "Glide-Fachmodul geladen"
TEXTE = {"de": ("Kennzahlen", "Noch nichts da", "Anlegen"), "en": ("Metrics", "Nothing yet", "Create")}
themen = {"hell": {"card": "#FFFFFF", "bg": "#EEF0F4", "text": "#111111", "muted": "#555555", "accent": "#225588"},
          "dunkel": {"card": "#1E1E22", "bg": "#121214", "text": "#EEEEEE", "muted": "#AAAAAA", "accent": "#88AAFF"}}
zustand = {"thema": "hell", "sprache": "de"}
ctx = b.BentoContext.for_host(theme_provider=lambda: themen[zustand["thema"]],
                              token_provider=lambda: {"card_min_width": 260, "gap_relaxed": 12, "card_radius": 10})
root = tk.Tk(); root.geometry("1000x700")
grid = b.BentoGrid(root, context=ctx); grid.pack(fill="both", expand=True)
specs = [b.BentoCardSpec("a", span=2, weight=3), b.BentoCardSpec("b", weight=3), b.BentoCardSpec("c"), b.BentoCardSpec("d")]
karten = {}
def aufbauen():
    t = TEXTE[zustand["sprache"]]
    for s in specs:
        alt = karten.pop(s.key, None)
        if alt: grid.remove_card(s.key); alt.destroy()
        k = b.BentoCard(grid, context=ctx, title=f"{t[0]} {s.key}", spec=s)
        b.BentoEmptyState(k.body, context=ctx, title=t[1], description=t[1], action=(t[2], lambda: None, "accent"),
                          secondary_action=(t[2] + " 2", lambda: None, "muted")).pack(fill="x")
        karten[s.key] = k; grid.add_card(k)
def pump():
    for _ in range(3): root.update()
aufbauen(); pump(); grid.reflow(); pump()
assert grid.current_columns == 3, grid.current_columns
assert not grid._header_frame.winfo_ismapped(), "leerer Kompatibilitätsrahmen beansprucht keinen Platz"
assert grid._columns_frame.winfo_y() == 0, grid._columns_frame.winfo_y()
a, bb = karten["a"], karten["b"]
assert a.winfo_rootx() + a.winfo_width() <= bb.winfo_rootx() and a.winfo_width() > bb.winfo_width() * 1.5
for breite, spalten in ((700, 2), (400, 1), (1000, 3)):
    root.geometry(f"{breite}x700"); pump(); grid.reflow(); pump()
    assert grid.current_columns == spalten, (breite, grid.current_columns)
zustand["thema"] = "dunkel"; ctx.refresh_from_host(); grid.update_theme(ctx); pump()
assert grid.cget("bg") == themen["dunkel"]["bg"]
zustand["sprache"] = "en"; aufbauen(); pump(); grid.reflow(); pump()
assert karten["a"].winfo_exists() and len(grid._cards) == 4
grid.schedule_layout(); grid.destroy(); pump()
# Galerie im Fremdhost (Shell 0.7.0/Bento 0.3.0): dieselben Register und Builder wie in Glide.
from glide_shell import conformance
from glide_shell.showcase import SHELL_COMPONENTS, ShowcaseEnv, ShowcaseRegistry, shell_entries
from glide_bento.showcase import BENTO_COMPONENTS, bento_entries
register = ShowcaseRegistry(shell_entries() + bento_entries())
assert register.coverage(SHELL_COMPONENTS + BENTO_COMPONENTS) == []
fenster = tk.Frame(root, bg=themen["dunkel"]["bg"]); fenster.pack(fill="both", expand=True)
umgebung = ShowcaseEnv(palette=dict(themen["dunkel"], input="#2A2A2E", input_border="#444444", selection="#335588"),
                       font=lambda groesse=10, gewicht="normal": ("TkDefaultFont", groesse, gewicht),
                       extra={"bento_context": ctx})
gebaut = [e.build(fenster, umgebung) for e in register]
for widget in gebaut:
    widget.pack(fill="x")
pump()
assert len(gebaut) == len(register) and all(w.winfo_exists() for w in gebaut)
fenster.destroy(); pump()
befunde = conformance.check_project(".")
assert befunde == [], befunde
# Kontextproben für drei Startseiten mit derselben öffentlichen Kartenanatomie.
# Alle Inhalte sind künstlich. Die Aktionen liefern nur ihre stabile ID zurück.
reference_homes = {
    "Glide": (
        ("today", "Heute", "2 Aufgaben geplant", "Tagesplan", 2),
        ("capture", "Schnellerfassung", "Aufgaben im Eingang sammeln", "Aufgabe erfassen", 1),
        ("projects", "Aktive Projekte", "Website · 3 Aufgaben offen", "Projekt öffnen", 2),
        ("knowledge", "Wissen", "Notizen und Seiten", "Seiten öffnen", 1),
    ),
    "STEPS": (
        ("composition", "Komposition", "Skizze · 8 Takte", "Skizze öffnen", 2),
        ("keyboard", "Keyboard", "Klaviatur und Akkorde", "Keyboard öffnen", 1),
        ("progressions", "Progressionen", "Entwurf · 4 Akkorde", "Progression öffnen", 2),
        ("learning", "Lernbibliothek", "Harmonik und Übungen", "Bibliothek öffnen", 1),
    ),
    "Chess & Chains": (
        ("play", "Spielen", "Aktuelle Partie · Zug 18", "Partie fortsetzen", 2),
        ("training", "Training", "Taktikaufgaben", "Training öffnen", 1),
        ("analysis", "Analyse", "Gespeicherte Stellung", "Analyse öffnen", 2),
        ("archive", "Partiearchiv", "Abgeschlossene Partien", "Archiv öffnen", 1),
    ),
}
for product, composition in reference_homes.items():
    header = tk.Label(root, text=product, bg=ctx.resolve_color("card_bg"), fg=ctx.resolve_color("text"))
    header.pack(anchor="w")
    preview = b.BentoGrid(root, context=ctx)
    preview.pack(fill="both", expand=True)
    opened = []
    actions = []
    cards = {}
    for order, (key, title, preview_text, command, span) in enumerate(composition):
        spec = b.BentoCardSpec(key, span=span, order=order, variant="featured" if span == 2 else "standard")
        card = b.BentoCard(preview, context=ctx, title=title, spec=spec)
        tk.Label(card.body, text=preview_text, bg=ctx.resolve_color("card_bg"),
                 fg=ctx.resolve_color("text")).pack(anchor="w")
        row = b.BentoActions(card.body, ctx, actions=[(command, lambda value=key: opened.append(value), "accent")])
        row.pack(fill="x")
        actions.append(row.buttons[0])
        preview.add_card(card)
        cards[key] = card
    for width, columns in ((440, 1), (680, 2), (1000, 3)):
        root.geometry(f"{width}x700")
        pump()
        preview.reflow()
        pump()
        assert preview.current_columns == columns, (product, width, preview.current_columns)
        featured = cards[composition[0][0]]
        compact = cards[composition[1][0]]
        if columns > 1:
            assert featured.winfo_width() > compact.winfo_width(), product
    for button in actions:
        button.invoke()
    assert opened == [item[0] for item in composition], (product, opened)
    preview.destroy()
    header.destroy()
    pump()
root.destroy()
print("Referenzhost OK: Multi-Span, Breakpoints, eigene Tokens/Themen, Sprachwechsel, Galerie, Konformität, Abbau")
