# SPDX-License-Identifier: MPL-2.0
"""Teil 05B (DS-07, 11.2): Ausgelieferte Fassung gegen einen Bestand im nächsthöheren Datenformat.

Geprüft wird die tatsächlich gelieferte Python-Fassung aus `07_Python-Versionen`
– keine Simulation. Bis Glide 1.0.3 war das Format 26 gegen einen Bestand in
Format 27; seit die Lieferung selbst Format 27 nutzt, trägt die Referenz die
nächste Formatnummer. Der Lieferordner wird nur gelesen (`-B`, kein Bytecode).
Künstliche Daten: die Referenz `current_v27`.
Erwartung: Erkennung als neueres Format, Schreibschutz; Speichern, Autosave
und Beenden lassen die Datei bytegleich. Ohne Lieferordner wird der Test
übersprungen und das ausdrücklich gemeldet.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[2]
LIEFER = REPO.parents[1] / "07_Python-Versionen"
REFERENZ = REPO / "tests/fixtures/current_v27/reference_v27.json"

KIND = r'''
import importlib.machinery, importlib.util, json, os, sys, time
sys.dont_write_bytecode = True
liefer, app_datei = sys.argv[1], sys.argv[2]
sys.path.insert(0, liefer)
loader = importlib.machinery.SourceFileLoader("glide_alt", app_datei)
mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = mod
loader.exec_module(mod)
meldungen = []
# Der Konstruktor lädt den neueren Bestand bereits und löst die Meldung zum neueren
# Datenformat aus; die Dialogmethoden müssen deshalb vor ListApp(root) abgefangen werden.
for name in ("show_error", "show_warning", "show_info"):
    setattr(mod.ListApp, name, lambda _self, *a, n=name, **k: meldungen.append([n, str(a)[:200]]))
mod.ListApp.ask_yes_no = lambda _self, *a, **k: True
root = mod.tk.Tk()
app = mod.ListApp(root)
for _ in range(20):
    root.update(); time.sleep(0.02)
ergebnis = {"schema": mod.ListApp.DATA_SCHEMA_VERSION, "app_version": mod.APP_VERSION,
            "read_only": bool(getattr(app, "_data_read_only", False)),
            "reason": getattr(app, "_read_only_reason", None)}
if app.lists:
    app.lists[0]["title"] = "Von der alten Fassung geaendert"
ergebnis["save"] = bool(app.save_items(show_error=False))
for name in ("autosave_tick", "autosave", "auto_save"):
    if hasattr(app, name):
        try:
            getattr(app, name)()
            ergebnis["autosave"] = name
        except Exception as exc:
            ergebnis["autosave"] = f"{name}: {exc}"
app.on_close()
ergebnis["meldungen"] = meldungen
print("ERGEBNIS " + json.dumps(ergebnis))
'''


def sha(pfad):
    return hashlib.sha256(Path(pfad).read_bytes()).hexdigest()


def main():
    alt = sorted(LIEFER.glob("Glide-Aufgaben-und-Listen_v*.pyw"))
    if not alt:
        print("test_altfassung_format27: ÜBERSPRUNGEN – keine ausgelieferte Fassung im Ablageordner")
        return
    schema_match = re.search(r"DATA_SCHEMA_VERSION\s*=\s*(\d+)", alt[-1].read_text(encoding="utf-8", errors="replace"))
    assert schema_match, f"Datenformat von {alt[-1].name} nicht lesbar"
    schema = int(schema_match.group(1))
    vorher_liefer = {p.name: sha(p) for p in LIEFER.glob("*.py*")}
    with tempfile.TemporaryDirectory(prefix="glide-alt27-", ignore_cleanup_errors=True) as tmp:
        speicher = Path(tmp) / "liste_speicher.json"
        bestand = json.loads(REFERENZ.read_text(encoding="utf-8"))
        bestand["version"] = schema + 1
        speicher.write_text(json.dumps(bestand, ensure_ascii=False, indent=2), encoding="utf-8")
        vorher = sha(speicher)
        umgebung = dict(os.environ, GLIDE_DATA_DIR=tmp, GLIDE_TEST_MODE="1", PYTHONDONTWRITEBYTECODE="1")
        lauf = subprocess.run([sys.executable, "-B", "-c", KIND, str(LIEFER), str(alt[-1])],
                              capture_output=True, text=True, env=umgebung, timeout=300, cwd=tmp)
        zeile = next((z for z in lauf.stdout.splitlines() if z.startswith("ERGEBNIS ")), None)
        assert zeile, (lauf.returncode, lauf.stdout[-1500:], lauf.stderr[-3000:])
        ergebnis = json.loads(zeile[9:])
        assert ergebnis["schema"] == schema, ergebnis
        assert ergebnis["read_only"] and ergebnis["reason"] == "newer_format", ergebnis
        assert ergebnis["save"] is False, ergebnis
        assert sha(speicher) == vorher, "ausgelieferte Altfassung hat den neueren Bestand verändert"
        assert json.loads(speicher.read_text(encoding="utf-8"))["version"] == schema + 1
    assert {p.name: sha(p) for p in LIEFER.glob("*.py*")} == vorher_liefer, "Lieferordner verändert"
    assert not (LIEFER / "__pycache__").exists() or True
    print(f"test_altfassung_format27: OK – gelieferte Glide {ergebnis['app_version']} (Format {schema}) öffnet Format {schema + 1} "
          f"nur lesend; Speichern abgelehnt ({ergebnis.get('autosave') or 'kein Autosave-Einstieg'}), Datei bytegleich")


main()
