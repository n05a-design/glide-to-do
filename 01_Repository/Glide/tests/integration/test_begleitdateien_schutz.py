# SPDX-License-Identifier: MPL-2.0
"""M6.4 (T433): Kurz belegte oder defekte Dateien beim Start gehen nie still verloren.

Echte App mit Tk, künstliche Daten, ein eigener Prozess und Datenordner je Fall.
Die Belegung wird beim ersten Lesen der App eingespeist. Bis V1.141.54 lud Glide
dann still Vorgaben und überschrieb Einstellungen (samt Pinnwänden), eigene
Vorlagen und den Bestand beim nächsten Speichern. `--app` erlaubt die rote
Gegenprobe, `--fall` einzelne Fälle.
"""
import argparse
import builtins
import errno
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

REPO = Path(__file__).resolve().parents[2]
V27 = (REPO / "tests/fixtures/current_v27/reference_v27.json").read_bytes()
EIGENE = "Meine eigene Vorlage"


def laden(ordner, pfad):
    os.environ.update(GLIDE_DATA_DIR=str(ordner), GLIDE_TEST_MODE="1")
    sys.path.insert(0, str(pfad.parent))
    loader = importlib.machinery.SourceFileLoader("glide_begleitdateien", str(pfad))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
    sys.modules[loader.name] = mod
    loader.exec_module(mod)
    return mod


class Sitzung:
    def __init__(self, ordner, pfad):
        self.mod = mod = laden(ordner, pfad)
        self.meldungen = []
        for name in ("show_error", "show_warning", "show_info"):
            setattr(mod.ListApp, name, lambda _app, *a, _name=name, **k: self.meldungen.append((_name,) + a))
        mod.ListApp.ask_yes_no = lambda *a, **k: False
        self.daten, self.einstellungen, self.vorlagen = map(
            Path, (mod.SAVE_FILE, mod.SETTINGS_FILE, mod.TEMPLATES_FILE))
        self.sicherungen = Path(mod.BACKUP_DIR)

    def start(self):
        self.root = self.mod.tk.Tk()
        self.app = self.mod.ListApp(self.root)
        ende = time.monotonic() + 1.0
        while time.monotonic() < ende:  # Startmeldungen folgen nach 700 ms
            self.root.update()
            time.sleep(0.01)
        return self.app

    def grundbestand(self):
        self.daten.write_bytes(V27)
        app = self.start()
        app.settings["pinboards"] = {"global": {"cards": [{"item_id": app.lists[0]["id"], "x": 40, "y": 60}],
                                                "connections": []}}
        app.settings["daily_capacity_minutes"] = 217
        assert app.save_settings()
        app.templates.append(dict(app.templates[0], id="eigene-1", title=EIGENE))
        assert app.save_templates()
        app.on_close()
        assert json.loads(self.einstellungen.read_text(encoding="utf-8"))["daily_capacity_minutes"] == 217
        self.meldungen.clear()

    def belegen(self, ziel, fehler, anzahl):
        """Die ersten `anzahl` Leseversuche der Datei scheitern wie bei fremder Belegung."""
        rest = [anzahl]

        def oeffnen(path, mode="r", *a, **k):
            if (rest[0] and mode.startswith("r") and isinstance(path, (str, os.PathLike))
                    and os.path.normcase(os.fspath(path)) == os.path.normcase(str(ziel))):
                rest[0] -= 1
                raise fehler
            return builtins.open(path, mode, *a, **k)
        self.mod.open = self.mod.glide_storage.open = oeffnen
        return rest

    def alles_speichern(self):
        self.app.lists[0]["title"] = "Neuer Titel"
        self.app.dirty = True
        return self.app.save_items(), self.app.save_settings(), self.app.save_templates()


DAUERHAFT = PermissionError(errno.EACCES, "kein Zugriff (simuliert)")
KURZ = OSError(errno.EBUSY, "kurz belegt (simuliert)")


def fall_kurz_belegt(s):
    for ziel in (s.einstellungen, s.vorlagen, s.daten):
        rest = s.belegen(ziel, KURZ, 2)
        app = s.start()
        assert rest[0] == 0, "Belegung nicht ausgelöst"
        assert app.settings["daily_capacity_minutes"] == 217
        assert any(v["title"] == EIGENE for v in app.templates)
        assert s.alles_speichern() == (True, True, True)
        assert not s.app.storage_health().failures and not s.meldungen, s.meldungen
        app.on_close()
    return "Einstellungen, Vorlagen und Bestand nach kurzer Belegung vollständig geladen"


def fall_gesperrt(s):
    s.mod.glide_storage.READ_RETRY_SECONDS = 0.05
    for art, ziel, stelle in (("settings", s.einstellungen, 1), ("templates", s.vorlagen, 2)):
        vorher = ziel.read_bytes()
        s.belegen(ziel, DAUERHAFT, 100)
        app = s.start()
        assert art in app.storage_health().failures, "Sperre nicht sichtbar"
        s.belegen(ziel, DAUERHAFT, 0)  # danach wieder frei: trotzdem nicht ersetzen
        ergebnis = s.alles_speichern()
        assert ergebnis[0] and not ergebnis[stelle], ergebnis
        app.on_close()
        assert ziel.read_bytes() == vorher, f"{art} überschrieben"
        app = s.start()
        assert not app.storage_health().failures
        assert app.settings["daily_capacity_minutes"] == 217 and any(v["title"] == EIGENE for v in app.templates)
        app.on_close()
    vorher = s.daten.read_bytes()
    s.meldungen.clear()
    s.belegen(s.daten, DAUERHAFT, 100)  # Windows wiederholt „Zugriff verweigert“
    app = s.start()
    assert app._data_read_only and any(m[0] == "show_error" for m in s.meldungen)
    s.belegen(s.daten, DAUERHAFT, 0)
    assert not s.alles_speichern()[0]
    app.ask_yes_no_cancel = lambda *a, **k: False  # Rückfrage: nicht erneut speichern, …
    app.ask_yes_no = lambda *a, **k: True  # … ohne Speichern schließen
    app.on_close()
    assert s.daten.read_bytes() == vorher, "Bestand durch leeren Start ersetzt"
    return "Gesperrte Dateien gemeldet und unverändert; der nächste Start liest sie vollständig"


def fall_defekt(s):
    for ziel, name in ((s.einstellungen, "einstellungen_unlesbar_"), (s.vorlagen, "vorlagen_unlesbar_")):
        for runde in range(2):  # auch der zweite Defekt behält sein Original
            kaputt = ziel.read_bytes()[:-20 - runde]
            ziel.write_bytes(kaputt)
            s.meldungen.clear()
            app = s.start()
            assert any(m[0] == "show_warning" and name in m[2] for m in s.meldungen), s.meldungen
            assert s.alles_speichern() == (True, True, True)
            app.on_close()
            assert any(p.read_bytes() == kaputt for p in s.sicherungen.glob(name + "*.json")), name
            json.loads(ziel.read_text(encoding="utf-8"))
    return "Defekte Einstellungen und Vorlagen gemeldet, bytegleich gesichert und wieder speicherbar"


FAELLE = {"kurz_belegt": fall_kurz_belegt, "gesperrt": fall_gesperrt, "defekt": fall_defekt}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--app", type=Path, default=REPO / "src/glide/app.pyw")
    parser.add_argument("--fall", choices=FAELLE)
    parser.add_argument("--ordner", type=Path)
    args = parser.parse_args()
    if args.ordner:
        sitzung = Sitzung(args.ordner, args.app.resolve())
        sitzung.grundbestand()
        print(f"{args.fall}: {FAELLE[args.fall](sitzung)}")
        return
    for fall in ([args.fall] if args.fall else FAELLE):
        with tempfile.TemporaryDirectory(prefix="glide-begleit-") as ordner:
            lauf = subprocess.run([sys.executable, "-B", __file__, "--app", str(args.app), "--fall", fall,
                                   "--ordner", ordner], capture_output=True, text=True, encoding="utf-8",
                                  env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=300)
        assert lauf.returncode == 0, f"{fall}\n{lauf.stdout[-1500:]}\n{lauf.stderr[-3000:]}"
        print(lauf.stdout.strip())
    print("test_begleitdateien_schutz: OK")


if __name__ == "__main__":
    main()
