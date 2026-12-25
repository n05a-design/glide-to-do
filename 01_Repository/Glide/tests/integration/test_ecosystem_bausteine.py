# SPDX-License-Identifier: MPL-2.0
"""Ecosystem E03–E05: Softwarekatalog, Marketing, Symbole, Diagramme, Caches, Hintergrund (T378).

Ohne Glide-Fachmodule; nur `glide_shell` und `glide_bento`. Prüft Verträge und
Randfälle: Katalog nur mit bekannten Angaben, Links nur über den Host-Öffner,
Symbolanbieter, Favoriten, Auswahl per Tastatur, unsichere SVG/PNG abgewiesen,
Diagramme mit leeren, einzelnen, fehlenden, negativen, gleichen und großen
Werten sowie langen Beschriftungen in Hell und Dunkel, Auswahl und Tastatur,
Zoom/Pan, gebündeltes Neuzeichnen, begrenzter Cache, Hintergrundaufträge mit
veralteten, abgebrochenen und fehlerhaften Ergebnissen und Abbau ohne offene Zeitgeber.
"""
import json
import shutil
import sys
import tempfile
import threading
import time
import tkinter as tk
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/glide"))
from glide_shell import background, color_roles, resources, software_catalog, symbol_picker, symbols, window_lifetime
import glide_bento as b
from glide_bento import charts as c, data as bd, marketing as m

assert not any(n in sys.modules for n in ("app", "ui_design", "i18n", "planning")), "Glide-Fachmodul geladen"
schritte = []


def pump(root, n=4):
    for _ in range(n):
        root.update_idletasks()
        root.update()


# --- Katalog ---------------------------------------------------------------------------------------------
katalog = software_catalog.load_ecosystem()
assert not katalog.problems, katalog.problems
assert [p.id for p in katalog.products()] == ["glide", "steps", "chess-and-chains"], [p.id for p in katalog.products()]
ERWARTETE_BESCHREIBUNGEN_EN = {
    "glide": "Desktop planner for projects, tasks, day planning, pinboards and pixel drawings. Connect tasks with pages and notes and shape your ideas.",
    "steps": "STEPS – An independent, open-source desktop app for creating chord progressions, exploring harmony, exporting MIDI files, and learning music theory.",
    "chess-and-chains": "Offline-first desktop chess app for local games, Puzzle Lab training, local study editing and original SVG pieces – no account, no cloud.",
}
for prod in katalog.products():
    assert software_catalog.text(prod.description, "en") == ERWARTETE_BESCHREIBUNGEN_EN[prod.id], prod.id
    assert len(software_catalog.text(prod.description, "de")) >= 60, prod.id
    assert software_catalog.text(prod.summary, "de") and software_catalog.text(prod.summary, "en"), prod.id
    assert prod.logo and software_catalog.validate_asset_path(prod.logo), (prod.id, prod.logo)
    svg_p = katalog.logo_path(prod, prefer_png=False)
    png_p = katalog.logo_path(prod, prefer_png=True)
    assert svg_p is not None and svg_p.is_file(), (prod.id, "svg fehlt")
    assert png_p is not None and png_p.is_file(), (prod.id, "png fehlt")
    assert symbols.inspect_svg(svg_p.read_bytes())[0], (prod.id, "svg unsicher")
    assert symbols.inspect_png(png_p.read_bytes())[0], (prod.id, "png ungültig")
steps = katalog.get("steps")
assert steps.known("platforms") is None, "unbekannte Plattformen dürfen nicht erfunden werden"
assert all(software_catalog.validate_url(u) for p in katalog.products() for u in p.links.values())
kaputt = software_catalog.parse({"format": "glide-software-catalog", "version": 1, "products": [
    {"id": "x1", "name": "X", "logo": "../secret.svg",
     "links": {"website": "http://unsicher.example", "repository": "javascript:alert(1)"},
     "brand_color": "rot", "status": "geheim"},
    {"id": "x2", "name": "X2", "logo": "/etc/passwd.png"},
    {"id": "x3", "name": "X3", "logo": "brand_assets/bad.exe"},
    {"id": "Ungültig!", "name": "Y"}, {"id": "x1", "name": "Doppelt"}]})
assert len(kaputt) == 3 and kaputt.get("x1").logo is None and kaputt.get("x2").logo is None and kaputt.get("x3").logo is None
assert not kaputt.get("x1").links and kaputt.get("x1").status == "unknown" and len(kaputt.problems) >= 8
assert software_catalog.parse({"format": "glide-software-catalog", "version": 99}).problems
geoeffnet = []
assert not software_catalog.open_link("file:///etc/passwd", geoeffnet.append) and geoeffnet == []
schritte.append("Katalog: 3 Produkte in fester Reihenfolge, offizielle DE/EN-Beschreibungen, 6 sichere Logo-Assets, unsichere Pfade/Links/Farben/Status abgewiesen")

# --- Symbole (Tk-frei) ---------------------------------------------------------------------------------------
gute_svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><rect width="16" height="16" fill="#123456"/></svg>'
assert symbols.inspect_svg(gute_svg)[0]
for boese in (b'<!DOCTYPE svg [<!ENTITY x "y">]><svg/>', b'<svg><script>alert(1)</script></svg>',
              b'<svg onload="x()"/>', b'<svg xmlns:xlink="http://www.w3.org/1999/xlink"><image xlink:href="https://e.example/a.png"/></svg>',
              b'<svg><foreignObject/></svg>', b'<svg><rect style="fill:url(https://e.example/x)"/></svg>', b"<html/>", b"<svg"):
    assert not symbols.inspect_svg(boese)[0], boese
png = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR" + (16).to_bytes(4, "big") * 2 + b"\x08\x06\x00\x00\x00"
assert symbols.inspect_png(png)[0] and not symbols.inspect_png(b"GIF89a")[0]
assert not symbols.inspect_png(b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\x0dIHDR" + (99999).to_bytes(4, "big") * 2)[0]
reg = symbols.SymbolRegistry({
    "sys": lambda: [symbols.Symbol(f"sys:{n}", n.title(), "Allgemein", "system", "glyph", license="MPL-2.0", resource=g)
                    for n, g in (("stern", "★"), ("herz", "♥"), ("pfeil", "→"))],
    "kaputt": lambda: 1 / 0,
    "ohne": lambda: [symbols.Symbol("ohne:x", "X", "Y", "system", "glyph")]})
assert len(reg) == 3 and any("provider failed" in p for p in reg.problems) and any("without licence" in p for p in reg.problems)
assert [s.id for s in reg.search("herz")] == ["sys:herz"]
zustand = symbols.SymbolState()
zustand.toggle_favorite("sys:stern")
schritte.append("Symbole: sichere SVG/PNG-Prüfung (8 Angriffsmuster abgewiesen), Anbieter, Lizenzpflicht, Suche")

# --- Cache ---------------------------------------------------------------------------------------------------
cache = resources.BoundedCache("probe", max_entries=3, max_cost=10, cost=len)
for k in "abcd":
    cache.put(k, "xx")
assert "a" not in cache and len(cache) == 3 and cache.stats()["evictions"] == 1
cache.get("b"); cache.get("zz")
assert cache.stats()["hits"] == 1 and cache.stats()["misses"] == 1
cache.put("gross", "x" * 50)
assert "gross" not in cache, "Eintrag über dem Budget darf nicht gehalten werden"
assert cache.invalidate(lambda k: k in ("b", "c")) == 2
schritte.append("Cache: Anzahl- und Kostenbudget, LRU, Statistik, Invalidierung")

root = tk.Tk()
root.geometry("900x700+20+20")
fehler = []
root.report_callback_exception = lambda *exc: fehler.append(repr(exc[1]))
themen = {}
for modus in ("light", "dark"):
    themen[modus] = color_roles.with_accent(color_roles.neutral_theme(modus), "#0F766E")

# --- Marketing (E06-M: alle 3 Produkte, Original-Logos, DE/EN, DPI, Cache, Gegenproben) ------------------------
for modus, roles in themen.items():
    ctx = b.BentoContext.for_host(theme_provider=lambda r=roles: r)
    for ident, sprache, badge in (("glide", "de", "Diese Anwendung"), ("steps", "en", "This app"), ("chess-and-chains", "de", "Diese Anwendung")):
        portfolio = m.PortfolioView(root, ctx, katalog, current_id=ident, language=sprache, on_link=geoeffnet.append)
        portfolio.pack(fill="both", expand=True)
        pump(root)
        assert list(portfolio.cards.keys()) == ["glide", "steps", "chess-and-chains"], list(portfolio.cards.keys())
        assert not portfolio.logo_provider.problems, portfolio.logo_provider.problems
        for pid, karte in portfolio.cards.items():
            assert karte.has_logo and karte.logo_image is not None, f"{modus}/{ident}/{pid}: echtes Logo fehlt (Monogramm zählt nicht)"
            assert karte.logo_image.width() >= 48 and karte.logo_image.height() >= 48
            assert karte.description_label is not None
            if sprache == "en":
                assert karte.description_label.cget("text") == ERWARTETE_BESCHREIBUNGEN_EN[pid]
            else:
                assert len(karte.description_label.cget("text")) >= 60
            if pid == ident:
                assert karte.current and karte.current_badge is not None and karte.current_badge.cget("text") == badge
            else:
                assert not karte.current and karte.current_badge is None
        karte = portfolio.cards["steps"]
        assert karte.link_targets and geoeffnet == []
        karte.actions.buttons[0].invoke()
        assert geoeffnet == [karte.link_targets[0]], geoeffnet
        geoeffnet.clear()
        cache_ref = portfolio.logo_provider.cache
        assert len(cache_ref) == 3
        portfolio.destroy()
        pump(root, 2)
        assert len(cache_ref) == 0, "Logo-Cache muss beim Abbau geleert werden"
ctx_light = b.BentoContext.for_host(theme_provider=lambda: themen["light"])
nur_andere = m.PortfolioView(root, ctx_light, katalog, current_id="glide", language="de", include_current=False, on_link=geoeffnet.append)
nur_andere.pack(fill="both", expand=True)
pump(root)
assert list(nur_andere.cards.keys()) == ["steps", "chess-and-chains"], list(nur_andere.cards.keys())
nur_andere.destroy()
prov_1x = m.CatalogLogoProvider(root, catalog=katalog, size=80, scale=1.0)
prov_15x = m.CatalogLogoProvider(root, catalog=katalog, size=80, scale=1.5)
prov_png = m.CatalogLogoProvider(root, catalog=katalog, size=80, scale=1.0, prefer_png=True)
img_1x = prov_1x(katalog.get("glide"))
img_1x_cached = prov_1x(katalog.get("glide"))
img_15x = prov_15x(katalog.get("glide"))
img_png = prov_png(katalog.get("chess-and-chains"))
assert img_1x is img_1x_cached and prov_1x.cache.stats()["hits"] >= 1
assert img_15x is not None and img_15x.width() > img_1x.width(), (img_1x.width(), img_15x.width())
assert img_png is not None and img_png.width() >= 48 and not prov_png.problems
prov_1x.clear(); prov_15x.clear(); prov_png.clear()
with tempfile.TemporaryDirectory(prefix="glide-logo-probe-") as tmp_dir:
    tmp_p = Path(tmp_dir)
    shutil.copy2(software_catalog.ECOSYSTEM_CATALOG, tmp_p / "ECOSYSTEM_CATALOG.json")
    (tmp_p / "brand_assets").mkdir()
    shutil.copy2(software_catalog.BRAND_ASSETS_DIR / "glide.svg", tmp_p / "brand_assets/glide.svg")
    (tmp_p / "brand_assets/chess-and-chains.svg").write_bytes(b'<svg xmlns="http://www.w3.org/2000/svg"><script>x()</script></svg>')
    defekt_kat = software_catalog.load(tmp_p / "ECOSYSTEM_CATALOG.json")
    defekt_pv = m.PortfolioView(root, ctx_light, defekt_kat, current_id="glide", language="de")
    assert defekt_pv.cards["glide"].has_logo is True
    assert defekt_pv.cards["steps"].has_logo is False, "fehlendes Logo muss auf Monogramm zurückfallen"
    assert defekt_pv.cards["chess-and-chains"].has_logo is False, "unsicheres SVG muss abgewiesen werden"
    assert len(defekt_pv.logo_provider.problems) >= 2, defekt_pv.logo_provider.problems
    defekt_pv.destroy()
assert m.monogram("Chess & Chains") == "CC"
# ProductAboutView: Hero + Schwesterprodukte ohne Doppelung + Technische Tabelle + Themewechsel + Abbau
about_probe = m.ProductAboutView(
    root,
    ctx_light,
    katalog,
    current_id="glide",
    app_info=software_catalog.AppInfo(product_id="glide", name="Glide", version="1.3.0", status="prerelease"),
    language="de",
    credits=("♥ KI-verstärkter Code", "♥ Menschliches Design"),
    extra_links=(("Webseite", "https://shaye.de"), ("Unsicher", "javascript:alert(1)")),
    on_link=geoeffnet.append,
)
about_probe.pack(fill="both", expand=True)
pump(root)
assert about_probe.has_hero_logo and about_probe.hero_logo_image is not None
assert about_probe.family_view is not None
assert list(about_probe.family_view.cards.keys()) == ["steps", "chess-and-chains"], list(about_probe.family_view.cards.keys())
import urllib.parse
assert any(
    urllib.parse.urlparse(u).scheme == "https" and urllib.parse.urlparse(u).hostname == "shaye.de"
    for u in about_probe.hero_link_targets
)
assert all(software_catalog.validate_url(u) for u in about_probe.hero_link_targets)
assert len(about_probe.technical_rows) >= 5
ctx_dark = b.BentoContext.for_host(theme_provider=lambda: themen["dark"])
about_probe.update_theme(ctx_dark)
pump(root, 2)
assert about_probe.cget("bg") == ctx_dark.resolve_color("canvas_bg")
hero_cache_ref = about_probe.hero_logo_provider.cache
card_cache_ref = about_probe.logo_provider.cache
about_probe.destroy()
pump(root, 2)
assert len(hero_cache_ref) == 0 and len(card_cache_ref) == 0, "ProductAboutView-Caches müssen beim Abbau geleert werden"
schritte.append("Marketing: alle 3 Produkte inkl. aktueller App + ProductAboutView (Hero, Geschwister ohne Doppelung, Technik-Tabelle, Themewechsel, Cache-Abbau)")

# --- Symbolauswahl ----------------------------------------------------------------------------------------------
bilder = []


def zeichnen(symbol, groesse, roles):
    bild = tk.PhotoImage(master=root, width=groesse, height=groesse)
    bild.put(roles["text"], to=(2, 2, groesse - 2, groesse - 2))
    bilder.append(bild)
    return bild


auswahl = symbol_picker.SymbolPicker(root, reg, themen["light"], zeichnen, state=zustand, title="Symbole")
pump(root)
auswahl.set_category(symbol_picker.FAVORITES)
assert auswahl.order == ["sys:stern"]
auswahl.set_category(symbol_picker.ALL)
auswahl.move(1)  # entspricht der Bindung <Right>
auswahl.move(1)
assert auswahl.selected == "sys:pfeil", auswahl.selected
erzeugt = len(bilder)
auswahl.fill()
assert len(bilder) - erzeugt <= 1, "Raster muss Bilder aus dem Cache wiederverwenden"
assert auswahl.choose(auswahl.selected) == "sys:pfeil" and zustand.recent[0] == "sys:pfeil"
assert not auswahl.dialog.winfo_exists()
leer = symbol_picker.SymbolPicker(root, reg, themen["dark"], lambda *_a: None, title="Leer")
leer.search.set("gibt es nicht")
leer.search.flush()
assert leer.order == []
leer.close()
schritte.append("Symbolauswahl: Favoriten, Tastatur, Cache-Wiederverwendung, Zuletzt verwendet, Leerzustand, Rückfalltext")

# --- Diagramme -------------------------------------------------------------------------------------------------
lang = "Eine sehr lange Beschriftung, die nicht in eine Achse passt"
faelle = {
    "leer": [bd.series("e", "Leer", [])],
    "einzeln": [bd.series("s", "Eins", [("A", 5)])],
    "fehlend": [bd.series("f", "Lücken", [("A", 3), ("B", None), ("C", 4), (lang, None), ("E", 2)])],
    "negativ": [bd.series("n", "Saldo", [("A", -4), ("B", 6), ("C", -1)])],
    "gleich": [bd.series("g", "Gleich", [("A", 7), ("B", 7)])],
    "gross": [bd.series("x", "Groß", [(f"P{i}", (i * 37) % 1000 * 1e6) for i in range(200)])],
    "viele": [bd.series(f"r{k}", f"Reihe {k}", [(f"T{i}", (i + k) % 9) for i in range(12)]) for k in range(9)],
    "ungueltig": [bd.series("u", "Ungültig", [("A", float("nan")), ("B", "x"), ("C", 1)])],
}
assert faelle["ungueltig"][0].missing == 2 and len(faelle["ungueltig"][0].problems) == 2
assert faelle["fehlend"][0].values()[1] is None, "fehlende Werte dürfen nicht null werden"
assert bd.extent(faelle["leer"]) is None and bd.nice_ticks(0, 1e9)[-1] >= 1e9
gebaut = 0
for modus, roles in themen.items():
    ctx = b.BentoContext.for_host(theme_provider=lambda r=roles: r)
    flaeche = tk.Frame(root)
    flaeche.pack(fill="both", expand=True)
    for name, reihen in faelle.items():
        for chart in (c.BarChart(flaeche, reihen, context=ctx), c.BarChart(flaeche, reihen, context=ctx, orientation="horizontal", mode="stacked"),
                      c.LineChart(flaeche, reihen, context=ctx, area=True), c.PieChart(flaeche, reihen[0], context=ctx, donut=True),
                      c.Sparkline(flaeche, reihen[0], context=ctx), c.RadarChart(flaeche, reihen, context=ctx)):
            chart.pack(fill="x")
            gebaut += 1
    pump(root)
    for widget in flaeche.winfo_children():
        widget.draw()
    flaeche.destroy()
    pump(root)
schritte.append(f"Diagramme: {gebaut} Darstellungen mit leeren, einzelnen, fehlenden, negativen, gleichen, großen, vielen und ungültigen Daten (hell/dunkel)")

ctx = b.BentoContext.for_host(theme_provider=lambda: themen["light"])
gewaehlt = []
balken = c.BarChart(root, faelle["fehlend"], context=ctx, on_select=gewaehlt.append, width=500)
balken.pack()
pump(root)
assert balken.elements() == ["f:0", "f:2", "f:4"], balken.elements()
balken.focus_force()
balken.move_selection(1)
balken.select(balken.selected)
assert gewaehlt == ["f:0"], gewaehlt
pump(root)  # Fokus- und Auswahlereignisse abarbeiten, bevor gezählt wird
vorher = balken.redraws
for _ in range(20):
    balken.schedule_draw()
pump(root)
assert balken.redraws - vorher == 1, f"20 Anforderungen müssen zu genau einem Neuzeichnen führen ({balken.redraws - vorher})"
linie = c.LineChart(root, faelle["gross"], context=ctx, width=500)
linie.pack()
pump(root)
linie._zoom(1, 250)
assert linie.view is not None and linie.view[1] - linie.view[0] < 199
fenster = linie.view
linie._pan(type("E", (), {"x": 300})())
linie._pan(type("E", (), {"x": 200})())
assert linie.view != fenster or fenster[1] == 199
linie.reset_view()
assert linie.view is None
linie.destroy()
heat = c.CalendarHeatmap(root, {"2026-11-02": 3, "2026-11-03": None, "2026-11-10": 1}, context=ctx)
heat.pack(fill="x")
zeit = c.Timeline(root, [bd.Span("a", "Planung", 0, 5, "Team A"), bd.Span("m", "Abnahme", 7, None, "Team B")], context=ctx)
zeit.pack(fill="x")
graph = c.GraphChart(root, [bd.Node("r", "Wurzel"), bd.Node("k1", "Kind 1", "r"), bd.Node("k2", "Kind 2", "r")],
                     [bd.Edge("k1", "k2"), bd.Edge("k2", "k1")], context=ctx)
graph.pack(fill="x")
pump(root)
assert set(graph.elements()) == {"r", "k1", "k2"} and graph.problems, "Zyklus muss gemeldet werden"
tabelle = c.BentoTable(root, ctx, [("name", "Name", "text"), ("wert", "Wert", "number")],
                       [{"id": "a", "name": "B", "wert": 2}, {"id": "b", "name": "A", "wert": None}, {"id": "c", "name": "C", "wert": 1}])
tabelle.pack()
tabelle.sort_by("wert")
assert [z["id"] for z in tabelle.sorted_rows()] == ["c", "a", "b"], "fehlende Werte stehen am Ende"
tabelle.sort_by("wert")
assert [z["id"] for z in tabelle.sorted_rows()] == ["a", "c", "b"]
# Schmale Karte (M3.4.3): Der lange Text weicht zuerst, Köpfe und Zahlen bleiben ganz.
schmales_fenster = tk.Toplevel(root)
rahmen = tk.Frame(schmales_fenster, width=260, height=120)
rahmen.pack_propagate(False)
rahmen.pack()
schmal = c.BentoTable(rahmen, ctx, [("name", "Projekt", "text"), ("wert", "Überfällig", "number"), ("frist", "Frist", "text")],
                      [{"id": "a", "name": "Umzug in die neue Werkstatt am Hafen im Frühjahr", "wert": 1234567, "frist": "03.01."}])
schmal.pack(fill="x")
pump(root)
name, wert, frist = schmal.labels["a"]
assert name.cget("text").endswith("…") and wert.cget("text") == bd.format_value(1234567) and frist.cget("text") == "03.01."
assert all(w.winfo_width() >= w.winfo_reqwidth() for w in schmal.winfo_children())
rahmen.configure(width=700)
pump(root)
assert name.cget("text") == "Umzug in die neue Werkstatt am Hafen im Frühjahr", "mehr Platz zeigt den ganzen Text"
# Große Schrift (M3.4.3): Beschriftungen bleiben in der Zeichenfläche und überdecken einander nicht.
gross = b.BentoContext(font_provider=lambda size, weight="normal": ("TkDefaultFont", size * 2, weight))
texte = ("Überfällig", "Aktiv", "Abgeschlossen", "Ohne Aufgaben")
balken = c.BarChart(rahmen, [bd.Series("s", "Lage", [bd.Point(f"p{i}", t, i + 1) for i, t in enumerate(texte)])], context=gross, height=170)
fortschritt = c.MultiProgress(rahmen, [("a", "Umzug in die neue Werkstatt", 1, 2), ("b", "Garten", 1, 1)], context=gross)
schmal.pack_forget()
rahmen.configure(width=400, height=400)
for grafik in (balken, fortschritt):
    grafik.pack(fill="x")
pump(root)
for grafik in (balken, fortschritt):
    kaesten = [grafik.bbox(i) for i in grafik.find_all() if grafik.type(i) == "text"]
    assert all(x0 >= -1 and y0 >= -1 and x1 <= grafik.winfo_width() + 1 and y1 <= grafik.winfo_height() + 1
               for x0, y0, x1, y1 in kaesten), (type(grafik).__name__, kaesten)
    for i, a in enumerate(kaesten):
        for b in kaesten[i + 1:]:
            assert a[2] <= b[0] + 2 or b[2] <= a[0] + 2 or a[3] <= b[1] + 8 or b[3] <= a[1] + 8, (type(grafik).__name__, a, b)
schmales_fenster.destroy()
for widget in (c.ProgressBar(root, 0.4, segments=5, target=0.8, context=ctx), c.ProgressBar(root, None, context=ctx),
               c.RadialProgress(root, 3, 4, semicircle=True, context=ctx), c.MultiProgress(root, [("x", "X", 2, 4), ("y", "Y", None, 4)], context=ctx),
               c.Badge(root, ctx, "Neu"), c.StatusDot(root, ctx, "warning", "Prüfen"),
               c.MetricTrend(root, ctx, "Offen", 12, previous=15, higher_is_better=False, trend=faelle["fehlend"][0])):
    widget.pack(fill="x")
pump(root)
schritte.append("Interaktion: Auswahl, Tastatur, 20 Anforderungen → 1 Neuzeichnen, Zoom/Pan, Kalender, Zeitachse, Graph mit Zyklus, sortierbare Tabelle, Fortschritt, Trend")

# --- Hintergrund ---------------------------------------------------------------------------------------------------
besitzer = tk.Frame(root)
besitzer.pack()
q = background.TaskQueue(besitzer, workers=2, max_pending=4, poll_ms=5)
ergebnisse, fehlerliste = [], []
tor = threading.Event()
haupt = threading.get_ident()
q.submit(lambda: (tor.wait(2), threading.get_ident())[1], on_done=lambda r: ergebnisse.append(("thread", r != haupt, threading.get_ident() == haupt)))
alt = q.submit(lambda: "alt", on_done=ergebnisse.append, key="suche")
neu = q.submit(lambda: "neu", on_done=ergebnisse.append, key="suche")
q.submit(lambda: 1 / 0, on_error=lambda e: fehlerliste.append(type(e).__name__))
tor.set()
ende = time.time() + 5
while time.time() < ende and len(ergebnisse) + len(fehlerliste) < 3:
    root.update()
    time.sleep(0.01)
assert ("thread", True, True) in ergebnisse, ergebnisse
assert "neu" in ergebnisse and "alt" not in ergebnisse and alt.state == "stale", (ergebnisse, alt.state)
assert fehlerliste == ["ZeroDivisionError"]
for _ in range(8):
    q.submit(time.sleep, 0.05)
assert q.stats()["refused"] >= 1, "volle Warteschlange muss ablehnen"
spaet = []
q.submit(lambda: "spät", on_done=spaet.append)
besitzer.destroy()
for _ in range(30):
    root.update()
    time.sleep(0.01)
assert spaet == [] and q.stats()["closed"], "nach dem Abbau keine Zustellung"
schritte.append("Hintergrund: Ergebnis im Tk-Thread, veraltete Ergebnisse verworfen, Fehlerweg, Begrenzung, keine Zustellung nach Abbau")

for w in list(root.winfo_children()):
    w.destroy()
pump(root)
assert not fehler, fehler
root.destroy()
print("test_ecosystem_bausteine: OK – " + "; ".join(schritte) + " (Windows-Tk, künstliche Daten)")
