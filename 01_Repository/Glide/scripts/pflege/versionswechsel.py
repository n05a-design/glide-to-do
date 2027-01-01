# SPDX-License-Identifier: MPL-2.0
"""Versionswechsel für Glide: Nummern, Fixtures und Standangaben.

Aufruf: python3 scripts/pflege/versionswechsel.py 3.33.0 01.10.2026
Legt keine Archivkopien an: Vorfassungen von Fixtures, Showcase, Vorlagen und
Dokumenten trägt Git (docs/DOKUMENTENPFLEGE.md). Bis 3.33.6 entstand hier je
Versionswechsel rund 75 MB Kopien; die CI-Grundstufe weist neue Archivkopien
zurück (tests/tools/ablagegroesse.py). Zum Schluss kürzt `ablage_kuerzen.py`
Archive und Nachweise auf die sieben neuesten Versionen und Fensterbilder auf
die drei neuesten (Entscheidung des Inhabers vom 03.10.2026).
"""
import pathlib
import argparse
import os
import tempfile
import re
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("version")
parser.add_argument("datum")
parser.add_argument("--ohne-git-index", action="store_true",
                    help="Aufbewahrung nur in Arbeitsdateien kürzen; den Git-Index nicht ändern")
parser.add_argument("--ohne-ablagekuerzung", action="store_true",
                    help="Versionswechsel ohne Löschen älterer lokaler Nachweise; separat prüfen")
args = parser.parse_args()
NEU, DATUM = args.version, args.datum
# Ablage-Wurzel: scripts/pflege → Glide → 01_Repository → Ablage
ABLAGE = pathlib.Path(__file__).resolve().parents[4]
REPO = ABLAGE / "01_Repository/Glide"
ALT = (REPO / "VERSION").read_text().strip()


HISTORISCH_MARKE = "<!-- historisch -->"
STANDPRAEFIX = re.compile(r"(Stand:? |Status as of |Stand der Dokumentationspflege: |Stand der Ablagebeschreibung |"
                          r"Entwicklungsstand )\d\d\.\d\d\.20\d\d")
INHALTSSTAND_DAMALS = re.compile(r"Inhaltsstand\s+damals")


def fortschreiben(zeile, alt, neu, datum):
    """Schreibt eine Standzeile, die R1 oder R2 der Standprüfung meldet (Klasse A) auf die neue Version fort (Klasse A).

    Belege (Marke `<!-- historisch -->`), Zeilen ohne Kopfzeilenform und der Teil
    ab „Inhaltsstand damals“ bleiben unverändert: Dort stehen App-, System- und
    Framework-Versionen, Commits und Daten eines abgeschlossenen Stands.
    """
    if HISTORISCH_MARKE in zeile:
        return zeile
    grenze = INHALTSSTAND_DAMALS.search(zeile)
    kopf, rest = (zeile[:grenze.start()], zeile[grenze.start():]) if grenze else (zeile, "")
    if alt not in kopf:
        return zeile  # keine alte Version im fortschreibbaren Teil: nie raten, von Hand prüfen
    kopf = kopf.replace(alt, neu)
    kopf = STANDPRAEFIX.sub(lambda m: re.sub(r"\d\d\.\d\d\.20\d\d$", datum, m.group(0)), kopf)
    return kopf + rest



def schreibe(pfad, text):
    """LF erhalten und einen Fehler beim Öffnen der Zieldatei nicht truncierend behandeln."""
    fd, name = tempfile.mkstemp(prefix=".glide-version-", suffix=".tmp", dir=pfad.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as file:
            file.write(text)
            file.flush()
            os.fsync(file.fileno())
        os.replace(name, pfad)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def ersetze(pfad, alt, neu, anzahl=1):
    text = pfad.read_text(encoding="utf-8")
    assert text.count(alt) == anzahl, (pfad, alt, text.count(alt))
    schreibe(pfad, text.replace(alt, neu))


ersetze(REPO / "src/glide/app.pyw", f'APP_VERSION = "{ALT}"', f'APP_VERSION = "{NEU}"')
schreibe(REPO / "VERSION", NEU + "\n")
ersetze(REPO / "tests/tools/releasedaten.py", f'APP_VERSION = "{ALT}"', f'APP_VERSION = "{NEU}"')
for name in ("test_glide.py", "test_glide_36.py", "test_features329.py"):
    ersetze(REPO / "tests/integration" / name, f'APP_VERSION == "{ALT}"', f'APP_VERSION == "{NEU}"')

beispiele = REPO / "tests/fixtures/beispiele"
for werkzeug, argumente in (("beispieldaten.py", []), ("rundgang.py", []),
                            ("showcase.py", []), ("showcase.py", ["--sprache", "en"]),
                            ("vorlagendaten.py", []),
                            ("releasedaten.py", ["--ziel", str(beispiele / f"glide_releaseplanung_{NEU}.glidebackup")])):
    lauf = subprocess.run([sys.executable, "-B", str(REPO / "tests/tools" / werkzeug), *argumente],
                          capture_output=True, text=True, timeout=900)
    assert lauf.returncode == 0, (werkzeug, lauf.stderr[-2000:])
    print("erzeugt:", werkzeug)
# Der englische Vorlagenkatalog folgt dem deutschen (D93, L4 seit 1.1.0).
lauf = subprocess.run([sys.executable, "-B", str(REPO / "scripts/pflege/vorlagen_englisch.py")],
                      capture_output=True, text=True, timeout=300)
assert lauf.returncode == 0, ("vorlagen_englisch.py", lauf.stdout[-2000:], lauf.stderr[-2000:])
print("erzeugt: vorlagen_englisch.py")

befund = subprocess.run([sys.executable, "-B", str(REPO / "tests/tools/standpruefung.py")],
                        capture_output=True, text=True, cwd=ABLAGE).stdout
# Nur R1 und R2 betreffen die Fortschreibung einer Standzeile (Klasse A). Alles
# andere, etwa R3 oder R16, zeigt einen inhaltlichen Widerspruch; ihn schreibt
# dieses Werkzeug nicht um, sondern meldet ihn am Ende.
ziele = {}
manuell = []
for zeile in befund.splitlines():
    treffer = re.match(r"- (.+?\.md):(\d+): (.*)", zeile)
    if not treffer:
        continue
    if re.search(r"\(R[12]\)$", treffer.group(3)):
        ziele.setdefault(treffer.group(1), set()).add(int(treffer.group(2)))
    else:
        manuell.append(zeile)
for datei, zeilen in sorted(ziele.items()):
    pfad = ABLAGE / datei
    text = pfad.read_text(encoding="utf-8").split("\n")
    for nummer in zeilen:
        # Nicht fortschreibbare Zeilen (Titel, Belege) bleiben unverändert; ist die Standprüfung
        # danach noch rot, meldet der Abschluss unten die verbleibenden Befunde.
        text[nummer - 1] = fortschreiben(text[nummer - 1], ALT, NEU, DATUM)
    schreibe(pfad, "\n".join(text))
print(f"{len(ziele)} Standangaben angepasst")
rest = subprocess.run([sys.executable, "-B", str(REPO / "tests/tools/standpruefung.py")],
                      capture_output=True, text=True, cwd=ABLAGE)
if rest.returncode != 0 or manuell:
    print("Standprüfung nach dem Versionswechsel nicht grün; Zeilen von Hand prüfen. Belege erhalten "
          "die Marke <!-- historisch -->, alte Komponentenstände stehen hinter „Inhaltsstand damals“:")
    print("\n".join(manuell) or rest.stdout)
    sys.exit(1)
if not args.ohne_ablagekuerzung:
    kuerzen = subprocess.run([sys.executable, "-B", str(REPO / "scripts/pflege/ablage_kuerzen.py"),
                             *(["--ohne-git-index"] if args.ohne_git_index else [])],
                             capture_output=True, text=True, cwd=REPO)
    assert kuerzen.returncode == 0, kuerzen.stderr[-2000:]
    print(kuerzen.stdout.strip().splitlines()[-1])
else:
    print("Ablagekürzung ausgelassen; ältere Nachweise bleiben erhalten.")
