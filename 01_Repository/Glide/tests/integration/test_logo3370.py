# SPDX-License-Identifier: MPL-2.0
"""Glättung, exakte Kleinbilder und Symbolabdeckung über echte UI-Einstiege.

--app und --fall erlauben getrennte Gegenproben gegen die Vorversion.
Ausschließlich künstliche Daten; native Sicht-/DPI-Abnahme bleibt getrennt.
"""
import argparse
import base64
import importlib.machinery
import importlib.util
import os
from pathlib import Path
import struct
import sys
import tempfile
from types import SimpleNamespace
import zlib

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--app",type=Path,default=Path(__file__).resolve().parents[2]/"src/glide/app.pyw")
parser.add_argument("--fall",choices=("logo","icons","symbole","marke","alle"),default="alle")
args=parser.parse_args()
sys.path.insert(0,str(args.app.resolve().parent))


def rgba(photo):
    encoded=photo.tk.call(photo.name,"data","-format","png")
    png=encoded if isinstance(encoded,bytes) else base64.b64decode(encoded)
    width,height,depth,kind=struct.unpack(">IIBB",png[16:26])
    assert depth==8 and kind in (2,6),(depth,kind)
    channels=4 if kind==6 else 3
    pos,compressed=8,b""
    while pos<len(png):
        count=struct.unpack_from(">I",png,pos)[0]
        if png[pos+4:pos+8]==b"IDAT":compressed+=png[pos+8:pos+8+count]
        pos+=count+12
    raw=zlib.decompress(compressed)
    rows=[];previous=bytearray(width*channels)
    def paeth(a,b,c):
        p=a+b-c;distances=(abs(p-a),abs(p-b),abs(p-c))
        return (a,b,c)[distances.index(min(distances))]
    for y in range(height):
        offset=y*(width*channels+1);filter=raw[offset]
        row=bytearray(raw[offset+1:offset+1+width*channels])
        for i in range(len(row)):
            left=row[i-channels] if i>=channels else 0
            above=previous[i]
            upper_left=previous[i-channels] if i>=channels else 0
            predictors=(0,left,above,(left+above)//2,paeth(left,above,upper_left))
            row[i]=(row[i]+predictors[filter])&255
        rows.extend(tuple(row[i:i+channels]) if channels==4 else (*row[i:i+channels],255)
                    for i in range(0,len(row),channels))
        previous=row
    return width,height,rows


with tempfile.TemporaryDirectory(prefix="glide-logo3370-") as data:
    os.environ["GLIDE_DATA_DIR"]=data;os.environ["GLIDE_TEST_MODE"]="1"
    loader=importlib.machinery.SourceFileLoader("glide_logo3370_test",str(args.app))
    mod=importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name,loader))
    sys.modules[loader.name]=mod;loader.exec_module(mod)
    root=mod.tk.Tk();root.geometry("1280x800+20+20")
    errors=[];root.report_callback_exception=lambda *e:errors.append(repr(e[1]))
    app=mod.ListApp(root);app.show_info=app.show_warning=app.show_error=lambda *a,**k:None
    logo=mod.glide_logo
    def settle():
        for _ in range(3):root.update_idletasks();root.update()
    try:
        settle()
        if args.fall in ("marke", "alle"):
            master = Path(__file__).resolve().parents[4] / "20_Grafik_Master/01_Logo/svg"
            for original, copies in (
                    ("Logo_Glide-01.svg", (logo.LOGO_FILE, logo.LOGO_SMALL_FILE)),
                    ("Logo_Glide-03.svg", (logo.ICON_FILE, logo.ICON_SMALL_FILE))):
                for name in copies:
                    assert Path(logo.resource_dir(), name).read_bytes() == (master/original).read_bytes(), (
                        "Laufzeit verwendet nicht exakt die neue freigegebene G-Kontur", name)
            def check_brand_image(photo, size):
                w, h, pixels = rgba(photo)
                assert (w, h) == (size, size)
                assert pixels[(size//2)*w + size//4][:3] == (255, 220, 11), (
                    "Gelber Hintergrund fehlt oder ist nach G-Kontur beschnitten", size)
                frame_pixel = pixels[(size//2)*w + size//32]
                assert frame_pixel[3] >= 240 and max(abs(a-b) for a, b in zip(frame_pixel[:3], (158, 74, 200))) <= 4, (
                    "Lilafarbener Außenrahmen fehlt", size)
                assert any(max(abs(a-b) for a,b in zip(pixel[:3], (158, 74, 200))) <= 10
                           and pixel[3] >= 240 for pixel in pixels), ("Neues lila G fehlt", size)
                assert pixels[0][3] == 0, ("Abgerundete Ecke nicht transparent", size)
            for size in (16, 32, 64, 256):
                check_brand_image(logo.square_icon(root, logo.icon_svg(0), size), size)
                check_brand_image(mod.tk.PhotoImage(master=root,
                    file=str(Path(logo.resource_dir(), f"glide-app-icon-{size}.png"))), size)
            # Explorer/EXE/Verknüpfung verwenden den ICO-Container, nicht
            # die Tk-SVGs: jede tatsächliche eingebettete PNG-Größe prüfen.
            ico = (Path(__file__).resolve().parents[2]/"assets/icons/glide.ico").read_bytes()
            assert struct.unpack_from("<HHH", ico) == (0, 1, 7)
            sizes = []
            for index in range(7):
                width, height, _colors, _reserved, _planes, _bits, count, offset = struct.unpack_from(
                    "<BBBBHHII", ico, 6 + 16 * index)
                size = width or 256
                assert size == (height or 256)
                sizes.append(size)
                check_brand_image(mod.tk.PhotoImage(master=root, data=ico[offset:offset+count], format="png"), size)
            assert sizes == [16, 24, 32, 48, 64, 128, 256], sizes
            checked = []
            for design, info in app.DESIGNS.items():
                if info["base"] != "dark" or info["layer"] == "minimal":
                    continue
                app.set_design(design)
                settle()
                for role in ("flag", "priority_medium", "due_today"):
                    assert app.theme[role].upper() == "#FFDC0B", (design, role, app.theme[role])
                    assert mod.contrast_ratio(app.theme[role], app.theme["card"]) >= 4.5, design
                checked.append(design)
            app.set_design("light")
            assert app.theme["flag"].upper() == "#A35F00", "Hellmodus-Gelb unbeauftragt geändert"
            app.set_design("minimal_dark")
            assert app.theme["flag"].upper() != "#FFDC0B", "Monochromes Design eingefärbt"
            print("OK Marke: bytegleiche neue G-Master in allen Größen; Lila/Gelb und transparente Ecken; Darkmode-Gelb", checked)
        if args.fall in ("logo","alle"):
            native=logo.has_svg;logo.has_svg=lambda master:False
            try:
                for height in (16,32,54,108):
                    for color in ("#0185E1","#AB12CD"):
                        photo=logo.logo_photo(root,height,color)
                        assert photo is not None,"Tk-8.6-Logo fehlt als geglättetes Bild"
                        w,h,pixels=rgba(photo)
                        assert h==height and w==photo.width()
                        alphas={p[3] for p in pixels}
                        assert 0 in alphas and 255 in alphas and len(alphas)>=16,(height,alphas)
                        expected=tuple(int(color[i:i+2],16) for i in (1,3,5))
                        shadow = logo.backdrop.hex_rgb(logo.shadow_color(color))
                        assert expected in {p[:3] for p in pixels if p[3] == 255}
                        assert any(p[:3] == shadow and p[3] > 40 for p in pixels), (height, shadow)
                        # Geometrische Mitte des freigegebenen Innenraums:
                        # ceil(Bildbreite) enthält einen transparenten Restpixel
                        # und darf die Abtastposition nicht verschieben.
                        name = logo.LOGO_SMALL_FILE if height in (16, 32) else logo.LOGO_FILE
                        face_rings = next(rings for fill, rings in logo.painted_paths(name, 32)
                                          if fill.lower() == logo.MASTER_FILL)
                        hole = face_rings[1]
                        left, right = min(x for x, y in hole), max(x for x, y in hole)
                        cx = left + (right - left) * .65  # Mitte der sichtbaren Öffnung neben dem Schatten
                        cy = (min(y for x, y in hole) + max(y for x, y in hole)) / 2
                        bx, by, _, bh = logo.bounding_box(name)
                        px, py = round((cx - bx) * h / bh - .5), round((cy - by) * h / bh - .5)
                        inside = pixels[py * w + px][3]
                        # Bei 16 px berührt der Schatten einen Teil des Pixels.
                        assert inside <= (25 if height == 16 else 0), (height, inside)
                assert logo.shadow_color(mod.glide_brand.LOGO_SHADOW) != mod.glide_brand.LOGO_SHADOW
                canvas=mod.tk.Canvas(root)
                app.draw_logo(canvas,54,"#AB12CD")
                assert canvas.type(canvas.find_withtag("logo")[0])=="image"
                assert int(canvas.cget("width"))==canvas._logo_image.width()
                canvas.destroy()
            finally:logo.has_svg=native
            if native(root):
                for background in ("#FFFFFF", "#181820"):
                    face = "#B17AF4"
                    shadow = logo.shadow_color(face, background)
                    assert shadow != face
                    _, _, pixels = rgba(logo.logo_photo(root, 96, face, background=background))
                    for color in (face, shadow):
                        rgb = logo.backdrop.hex_rgb(color)
                        assert any(p[3] >= 245 and max(abs(a-b) for a, b in zip(p[:3], rgb)) <= 4
                                   for p in pixels), (background, color)
            print("OK Logo: Alpha-Zwischentöne, getrennte Fläche und Schatten, Innenraum, native und PNG-Ausgabe")
        if args.fall in ("icons","alle"):
            native=logo.has_svg;logo.has_svg=lambda master:False
            original_sys=logo.sys;original_photo=logo.tk.PhotoImage;loaded=[]
            def photo(*a,**kw):
                if kw.get("file"):loaded.append(Path(kw["file"]))
                return original_photo(*a,**kw)
            try:
                logo.tk.PhotoImage=photo
                for platform in ("darwin","win32","linux"):
                    logo.sys=SimpleNamespace(platform=platform)
                    images=logo.icon_photos(root,(16,32,64,256))
                    assert [(p.width(),p.height()) for p in images]==[(n,n) for n in (16,32,64,256)],"App-Symbole nicht exakt in Zielgröße"
                    assert [p.name for p in loaded[-4:]]==[f"glide-app-icon{'-macos' if platform=='darwin' else ''}-{n}.png" for n in (16,32,64,256)],"Großes PNG statt Zielgrößen geladen"
                    assert all(p.stat().st_size<128*1024 for p in loaded[-4:])
            finally:
                logo.has_svg=native;logo.sys=original_sys;logo.tk.PhotoImage=original_photo
            if logo.has_svg(root):
                images=logo.icon_photos(root,(16,32,64,256))
                assert [(p.width(),p.height()) for p in images]==[(n,n) for n in (16,32,64,256)]
            print("OK App-Symbole: exakte Zielgrößen, direkte Kleinbild-Dateien, natives SVG")
        if args.fall in ("symbole","alle"):
            assert set(app.ICONS)==set(type(app).ICONS)
            for weight in ("normal","bold"):
                font=mod.tkfont.Font(root=root,family=app.ui_font_family(),size=app.ui_font_size(1),weight=weight)
                family=str(font.actual("family")).casefold()
                for name,text in app.ICONS.items():
                    assert font.measure(text)>0,name
                    # B10 (15.10.2026): Ein Zeichen darf gezielt aus einer einfarbigen
                    # Systemschrift kommen, die es nachweislich selbst enthält.
                    eigene=getattr(app,"_symbol_fonts",{}).get(name)
                    if eigene:
                        probe=mod.tkfont.Font(root=root,family=eigene,size=app.ui_font_size(1),weight=weight)
                        # D59: Symbolbegleiter DejaVu Sans neben den Systemschriften der Lupe.
                        assert (eigene in mod.glide_symbols.SYMBOL_FONT_FAMILIES
                                or eigene==mod.glide_symbols.BUNDLED_SYMBOL_FAMILY),(name,eigene)
                        assert all(str(root.tk.call("font","actual",probe.name,"-family",char)).casefold()==eigene.casefold()
                                   for char in text),("Systemschrift ohne Zeichen",name,text)
                        continue
                    assert all(str(root.tk.call("font","actual",font.name,"-family",char)).casefold()==family for char in text),("Ersatzschrift",name,text)
            assert app.search_button.text==app.ICONS["search"]
            app.search_button.command();settle()
            assert app._quick_open is not None and app._quick_open["panel"].winfo_ismapped()
            app.close_quick_open();settle()
            assert app._quick_open is None
            app.settings["ui_font_size"]="gross";app.apply_ui_font();app.apply_theme();settle()
            assert app.search_button.text==app.ICONS["search"]
            assert not hasattr(app, "settings_button")
            toggle = app.sidebar_toggle_button
            assert mod.tkfont.Font(root=root, font=toggle.font).measure(toggle.text) <= toggle.winfo_width()
            for name in ("search_button", "capture_button", "print_button"):
                button = getattr(app, name)
                assert button.text_width() + button.TEXT_INSET <= int(button.cget("width")), name
            app.set_design("pixel")
            app.set_home_view();settle()
            pixel_icons = [w for w in app.iter_descendants(app.home_content) if getattr(w, "_glide_symbol", None)]
            assert pixel_icons, "Pixel-Kachelköpfe ohne separat gesetzte Symbole"
            for icon in pixel_icons:
                font = mod.tkfont.Font(root=root, font=icon.cget("font"))
                assert all(str(root.tk.call("font", "actual", font.name, "-family", char)).casefold()
                           == str(font.actual("family")).casefold() for char in icon._glide_symbol)
            print("OK Symbole: vollständige Tabelle, beide Schriftschnitte, echter Sucheinstieg, große Schrift, Pixel-Kopf")
        assert not errors,errors
    finally:
        app.cancel_pending_callbacks();app.release_data_lock();root.destroy()
