# SPDX-License-Identifier: MPL-2.0
"""M6.4/M6.6 (T434): Abbruch und Schreibfehler an jeder einzelnen Schreibstelle.

Ein Audit-Hook zählt jeden schreibenden Dateizugriff der echten App im
Datenordner, vom Start über das Speichern bis zum Schließen.

* `abbruch`: Je Schreibstelle endet ein eigener Prozess dort hart. Bestand,
  Einstellungen und Vorlagen müssen danach vollständig alt oder neu sein, und
  der nächste Start muss sie laden und, wo nötig nach der vorgesehenen
  Freigabe, wieder speichern können.
* `fehler`: Jede Schreibstelle des Speicherns scheitert einmal (kein Platz,
  kein Zugriff). Misslungenes lässt die Datei bytegleich, hinterlässt keine
  Temporärdatei, und „Erneut speichern“ schreibt alles nach.

Künstliche Daten; ein Datenordner je Prozess.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import errno
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_begleitdateien_schutz as basis  # noqa: E402

ALT, NEU = "Alter Stand", "Neuer Stand"
LISTE = "fixture-tasks"
ABBRUCH, HAUPTDATEIEN = 77, ("liste_speicher.json", "settings.json", "vorlagen.json")


class Schreibstellen:
    """Ruft `bei(nummer, beschreibung)` vor jedem schreibenden Zugriff im Ordner."""

    def __init__(self, ordner, bei):
        self.ordner, self.bei, self.nummer, self.aktiv = str(ordner), bei, 0, False
        sys.addaudithook(self.hook)

    def hook(self, ereignis, a):
        if not self.aktiv:
            return
        if ereignis == "open":
            pfad, modus, flags = a
            schreibt = (isinstance(modus, str) and set(modus) & set("wax+")) or (
                isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT))
            if not schreibt or not isinstance(pfad, (str, os.PathLike)):
                return
            ziele = (pfad,)
        elif ereignis in ("os.rename", "os.link", "shutil.copyfile"):
            ziele = a[:2]
        elif ereignis in ("os.remove", "os.truncate"):
            ziele = a[:1]
        else:
            return
        if any(self.ordner in str(ziel) for ziel in ziele):
            self.nummer += 1
            self.bei(self.nummer, ereignis + " " + " -> ".join(Path(str(z)).name for z in ziele))


def sitzung(ordner, app):
    s = basis.Sitzung(Path(ordner), app)
    s.mod.ListApp.themed_message_dialog = lambda _app, *a, **k: s.meldungen.append(a) or False
    return s


def liste(listen):
    """Eine gewöhnliche Liste; den Namen des Eingangs setzt Glide beim Start selbst."""
    return next(eintrag for eintrag in listen if eintrag["id"] == LISTE)


def aendern(app, text):
    liste(app.lists)["title"] = text
    app.settings["profile_name"] = text
    next(v for v in app.templates if v["id"] == "eigene-1")["title"] = text


def speichern(app):
    return dict(zip(HAUPTDATEIEN, (app.save_items(show_error=False, force_backup=True),
                                   app.save_settings(), app.save_templates())))


def staende(ordner):
    """Der Text je Hauptdatei; eine unvollständige Datei scheitert schon am Lesen."""
    daten, einstellungen, vorlagen = (json.loads((Path(ordner) / n).read_text(encoding="utf-8")) for n in HAUPTDATEIEN)
    return (liste(daten["lists"])["title"], einstellungen["profile_name"],
            next(v["title"] for v in vorlagen["templates"] if v["id"] == "eigene-1"))


def grundbestand(ordner, app):
    s = sitzung(ordner, app)
    s.grundbestand()
    a = s.start()
    aendern(a, ALT)
    assert all(speichern(a).values())
    a.on_close()
    assert staende(ordner) == (ALT,) * 3


def lauf_kind(ordner, app, stelle):
    """Starten, ändern, speichern, schließen; hart enden, sobald `stelle` erreicht ist."""
    alle = []

    def bei(nummer, was):
        alle.append(was)
        if nummer == stelle:
            os.write(1, was.encode("utf-8"))
            os._exit(ABBRUCH)
    s = sitzung(ordner, app)
    stellen = Schreibstellen(ordner, bei)
    stellen.aktiv = True
    a = s.start()
    aendern(a, NEU)
    assert all(speichern(a).values())
    a.on_close()
    stellen.aktiv = False
    print(json.dumps(alle))


def danach_kind(ordner, app):
    """Der nächste Start nach dem Abbruch: laden wie auf der Platte, dann wieder speichern."""
    vorher = staende(ordner)
    a = sitzung(ordner, app).start()
    geladen = (liste(a.lists)["title"], a.settings["profile_name"],
               next(v["title"] for v in a.templates if v["id"] == "eigene-1"))
    assert geladen == vorher, (geladen, vorher)
    assert a.settings["daily_capacity_minutes"] == 217
    if a._data_read_only:  # fehlender Sitzungsabschluss: erst nach bewusster Freigabe schreiben
        assert a._read_only_reason == "recovery" and a._recovery_assessment.needs_recovery, a._read_only_reason
        a.ask_yes_no = lambda *_a, **_k: True
        assert a.resume_recovery_session() and liste(a.lists)["title"] == vorher[0]
    aendern(a, "Danach")
    assert all(speichern(a).values()) and not a.storage_health().failures
    a.on_close()
    assert staende(ordner) == ("Danach",) * 3
    assert not (Path(ordner) / "glide.lock").exists()


def fehler_kind(ordner, app):
    ziel, fehler, treffer = [0], [None], []

    def bei(nummer, was):
        if nummer == ziel[0]:
            treffer.append(was)
            raise fehler[0]
    s = sitzung(ordner, app)
    stellen = Schreibstellen(ordner, bei)
    a = s.start()
    # Kein Warten auf eine Sperre, die es hier nicht gibt.
    s.mod.time.sleep = lambda _dauer: None
    gesamt = 0
    for nummer, text in ((errno.ENOSPC, "kein Platz"), (errno.EACCES, "kein Zugriff")):
        stelle = 0
        while True:
            stelle += 1
            vorher = {n: (Path(ordner) / n).read_bytes() for n in HAUPTDATEIEN}
            marke = f"{text} {stelle}"
            aendern(a, marke)
            stellen.nummer, ziel[0], fehler[0], anzahl = 0, stelle, OSError(nummer, text), len(treffer)
            stellen.aktiv = True
            ergebnis = speichern(a)
            stellen.aktiv = False
            if len(treffer) == anzahl:
                break
            for name, gelungen in ergebnis.items():
                inhalt = (Path(ordner) / name).read_bytes()
                if gelungen is False and name != "liste_speicher.json":
                    assert inhalt == vorher[name], (treffer[-1], name)
            if not ergebnis["liste_speicher.json"]:
                assert (Path(ordner) / "liste_speicher.json").read_bytes() == vorher["liste_speicher.json"] and a.dirty
            assert not list(Path(ordner).glob(".glide-json-*.tmp")), treffer[-1]
            staende(ordner)
            assert a.retry_storage(), (treffer[-1], a.storage_health().failures)
            assert staende(ordner) == (marke,) * 3, (treffer[-1], staende(ordner))
            gesamt += 1
    assert gesamt >= 12, treffer
    a.on_close()
    print(f"fehler: {gesamt} Schreibfehler an {gesamt // 2} Stellen; nichts beschädigt, erneutes Speichern vollständig")


def kind(art, ordner, app, stelle=0, erwartet=0):
    lauf = subprocess.run([sys.executable, "-B", __file__, "--app", str(app), "--kind", art, "--ordner", str(ordner),
                           "--stelle", str(stelle)], capture_output=True, text=True, encoding="utf-8",
                          env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=180)
    assert lauf.returncode == erwartet, f"{art} {stelle}: {lauf.returncode}\n{lauf.stdout[-800:]}\n{lauf.stderr[-3000:]}"
    return lauf.stdout.strip()


def abbruch(vorlage, arbeit, app):
    def kopie(name):
        return Path(shutil.copytree(vorlage, arbeit / name))

    alle = json.loads(kind("lauf", kopie("alle"), app))
    anzahl = len(alle)
    assert anzahl >= 20, alle
    # Hauptdateien entstehen nur durch Umbenennen; sonst wäre ein halber Inhalt möglich.
    direkt = [was for was in alle if not was.startswith("os.rename ") and was.split(" ")[-1] in HAUPTDATEIEN]
    assert not direkt, f"Hauptdatei nicht atomar geschrieben: {direkt}"

    def eine(stelle):
        ordner = kopie(f"s{stelle}")
        was = kind("lauf", ordner, app, stelle, ABBRUCH)
        stand = staende(ordner)
        assert set(stand) <= {ALT, NEU}, (stelle, was, stand)
        try:
            kind("danach", ordner, app)
        except AssertionError as exc:
            return f"{stelle} ({was}): {exc}", stand
        return None, stand

    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        ergebnisse = list(pool.map(eine, range(1, anzahl + 1)))
    befunde = [befund for befund, _ in ergebnisse if befund]
    assert not befunde, "\n".join(befunde)
    gemischt = sum(len(set(stand)) > 1 for _, stand in ergebnisse)
    assert gemischt, "Kein Abbruch zwischen zwei Dateien getroffen"
    print(f"abbruch: {anzahl} Schreibstellen, jede Datei danach vollständig alt oder neu, nächster Start lädt und speichert")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--app", type=Path, default=basis.REPO / "src/glide/app.pyw")
    parser.add_argument("--fall", choices=("abbruch", "fehler"))
    parser.add_argument("--kind", choices=("grund", "lauf", "danach", "fehler"))
    parser.add_argument("--ordner", type=Path)
    parser.add_argument("--stelle", type=int, default=0)
    args = parser.parse_args()
    app = args.app.resolve()
    if args.kind == "lauf":
        return lauf_kind(args.ordner, app, args.stelle)
    if args.kind:
        return {"grund": grundbestand, "danach": danach_kind, "fehler": fehler_kind}[args.kind](args.ordner, app)
    with tempfile.TemporaryDirectory(prefix="glide-stellen-") as arbeit:
        arbeit = Path(arbeit)
        vorlage = arbeit / "grund"
        vorlage.mkdir()
        kind("grund", vorlage, app)
        if args.fall in (None, "fehler"):
            print(kind("fehler", shutil.copytree(vorlage, arbeit / "fehler"), app))
        if args.fall in (None, "abbruch"):
            abbruch(vorlage, arbeit, app)
    print("test_schreibstellen: OK")


if __name__ == "__main__":
    main()
