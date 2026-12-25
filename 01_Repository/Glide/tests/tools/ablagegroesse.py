#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Ablagegröße: verhindert, dass das Repository wieder aufgebläht wird.

Aufruf aus `01_Repository/Glide`:
    python3 -B tests/tools/ablagegroesse.py

Prüft alle versionierten Dateien der Ablage (`git ls-files`) gegen sieben Regeln.
Anlass: Bis 3.33.6 legten `versionswechsel.py` und `showcase_abgleich.py` bei
jedem Lauf vollständige Kopien des Showcase und der Beispieldaten in
Archivordner, und jede Vollprüfung brachte rund 25 MB Fensterbilder mit. Die
Arbeitskopie wuchs dadurch an einem Tag von 1,2 auf 2,0 GB, obwohl Git alle
Vorfassungen ohnehin vorhält. Am 03.10.2026 hat der Inhaber Archive und
Nachweise auf die sieben neuesten Versionen und Bildschirmfotos auf die drei
neuesten begrenzt. Mit D124 (25.12.2026) wurden zusätzlich strikte
Ordnerregeln für Marketing- und Grafik-Assets ergänzt.

1. Fehlreste: keine `*.fetch`-Dateien (Reste abgebrochener Übertragungen).
2. Archivkopien: keine Glide-Datendateien in Archivordnern unter
   `tests/fixtures` und `05_Probelisten_Testdaten/Showcase`.
3. Archivalter: Hauptdateien in `07_Python-Versionen/Archiv`, Nachweisordner
   `tests/qa-<Version>` und Releaseplanungen in `tests/fixtures/beispiele`
   gehören zu den sieben neuesten Versionen. Ausgenommen sind die
   Releaseplanungen in `DAUERHAFT` sowie ausdrücklich geschützte QA-Stände.
4. Fensterbilder: nur in den drei neuesten Versionen, gleich in welchem
   Bildordner (`fenster/`, `fensterbilder/`, `screenshots/`); Vollprüfungen nach
   3.33.6 versionieren den Ordner `fenster/` gar nicht mehr.
5. Einzeldateien bis 50 MB; GitHub warnt ab 50 MB und lehnt ab 100 MB ab.
6. Marketingablage (D124): unter `assets/marketing/` nur `README.md`, die
   aktive Marketinglinie `<Major.Minor>/` sowie `Archiv/README.md` und
   `Archiv/<Major.Minor>/` – keine losen Bilder, keine Altstände neben der
   aktiven Linie und keine abweichende Dateiversion `glide-<Major.Minor>-*`.
   In der aktiven Linie sind nur `glide-<Major.Minor>-*` und
   `github-social-preview-<de|en>.png` zulässig, damit kein Altstand ohne
   Versionsangabe im Namen unbemerkt daneben liegt.
7. Grafikablage (D124): keine losen Logo-Dateien direkt unter
   `20_Grafik_Master/01_Logo/`, keine überholten `2026-Glide-Logo*`-Exporte
   unter `Exporte/` und keine losen Bilddateien direkt unter
   `00_Arbeitsvorbereitung/`.

Liefert Exitcode 1 bei einem Fund. Die Regeln selbst sind Tk-frei und ohne
Git testbar (`test_ablagegroesse.py`); `scripts/pflege/ablage_kuerzen.py`
entfernt, was die Regeln 3 und 4 melden.
"""

from __future__ import annotations

from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src/glide"))
from release_notes import release_rank  # noqa: E402  Tk-frei; eine Quelle für den Versionsschnitt

ABLAGE = Path(__file__).resolve().parents[4]
QUELLBAUM = "01_Repository/Glide/"
DATENFORMATE = {".glidebackup", ".glideapp", ".glidetemplates"}
ARCHIVBEREICHE = (QUELLBAUM + "tests/fixtures/", "05_Probelisten_Testdaten/Showcase/")
ARCHIV_VERSIONEN = 7
BILDER_VERSIONEN = 3
FENSTERBILDER_BIS = (3, 33, 6)
# Die Altersgrenze gilt für jeden dieser Bildordner; das Git-Verbot nach 3.33.6 nur für `fenster/`.
BILDORDNER = frozenset({"fenster", "fensterbilder", "screenshots"})
GRENZE_MB = 50
MARKETINGBEREICH = QUELLBAUM + "assets/marketing/"
MARKETING_VERSION_ORDNER = re.compile(r"^[0-9]+\.[0-9]+$")
MARKETING_DATEI_VERSION = re.compile(r"^glide-([0-9]+\.[0-9]+)(?:[-_.]|$)", re.IGNORECASE)
MARKETING_VORSCHAUBILD = re.compile(r"^github-social-preview-(?:de|en)\.png$")
LOGO_BEREICH = "20_Grafik_Master/01_Logo/"
ARBEITSVORBEREITUNG_BILDER = re.compile(
    r"^00_Arbeitsvorbereitung/[^/]+\.(?:png|jpe?g|webp|gif|svg|ico|icns|tiff?|bmp|avif|heic)$",
    re.IGNORECASE,
)
_V = r"(\d+\.\d+\.\d+)"
# Pfade, deren Version die Aufbewahrung bestimmt.
VERSIONIERT = (
    # Bis 03.10.2026 mit Endung „_Z“ abgelegt; beide Schreibweisen zählen.
    re.compile(r"07_Python-Versionen/Archiv/Glide-Aufgaben-und-Listen_v" + _V + r"(?:_Z)?\.pyw"),
    re.compile(re.escape(QUELLBAUM) + r"tests/qa-" + _V + r"/.+"),
    re.compile(re.escape(QUELLBAUM) + r"tests/fixtures/beispiele/glide_releaseplanung_" + _V + r"\.glidebackup"),
)
QA_ORDNER = re.compile(re.escape(QUELLBAUM) + r"tests/qa-" + _V + r"/")
# Inhaberauftrag 08.11.2026: historische Nachweise im aktuellen Audit nicht
# löschen. Der bereits vorbereitete Altersabgang des Erststands wird bewahrt;
# Größen-, Fremdrest- und Bildregeln bleiben unverändert.
# 3.50.7 trägt den Bewahrungsnachtrag des laufenden Audits (AGENTS.md); mit 3.60.0 fiel es aus den sieben neuesten Versionen.
GESCHUETZTE_QA_VERSIONEN = frozenset({"3.50.0", "3.50.7"})
GESCHUETZTE_REFERENZEN = frozenset({QUELLBAUM + "tests/fixtures/beispiele/glide_releaseplanung_3.50.0.glidebackup",
                                    QUELLBAUM + "tests/fixtures/beispiele/glide_releaseplanung_3.50.7.glidebackup"})
# Bleiben außerhalb der sieben Versionen: je Datenformat die letzte
# Releaseplanung (11–19) als Lesbarkeitsbeleg der Fixtureprüfung und 3.30.0,
# die test_tempo330 als feste Messgrundlage liest.
DAUERHAFT = frozenset(
    QUELLBAUM + f"tests/fixtures/beispiele/glide_releaseplanung_{version}.glidebackup"
    for version in ("3.6.0", "3.7.0", "3.13.0", "3.18.0", "3.21.4", "3.25.0", "3.26.0",
                    "3.28.0", "3.29.0", "3.30.0"))


def als_tupel(version):
    return tuple(int(teil) for teil in version.split("."))


def versionslinie(version):
    """Major.Minor einer Versionsangabe (z. B. 1.4 aus 1.4.1), sonst None."""
    if not version:
        return None
    treffer = re.fullmatch(r"([0-9]+\.[0-9]+)(?:\.[0-9]+(?:[-+][a-zA-Z0-9.+-]+)?)?", version)
    return treffer.group(1) if treffer else None


def pfadversion(pfad):
    """Version, an der die Aufbewahrung eines Pfads hängt, sonst None."""
    for muster in VERSIONIERT:
        treffer = muster.fullmatch(pfad)
        if treffer:
            return treffer.group(1)
    return None


def neueste_versionen(eintraege, aktuell=None, anzahl=ARCHIV_VERSIONEN):
    """Die `anzahl` neuesten Versionen aus versionierten Pfaden und `aktuell`.

    „Neu“ meint die tatsächliche Release-Abfolge (`release_rank`): Die
    Entwicklungsreihe bis 3.70.0 liegt vor dem offiziellen Release 1.0.0.
    """
    versionen = {pfadversion(pfad) for pfad, _ in eintraege} - {None}
    if aktuell:
        versionen.add(re.split("[-+]", aktuell, maxsplit=1)[0])
    return set(sorted(versionen, key=release_rank)[-anzahl:])


def aktive_marketinglinie(marketing=ABLAGE / MARKETINGBEREICH):
    """Freigegebene Bildlinie im Marketing-README, unabhängig vom Entwicklungsstand."""
    readme = marketing / "README.md"
    if not readme.is_file():
        raise ValueError("D124: Marketing-README fehlt")
    text = readme.read_text(encoding="utf-8")
    marken = re.findall(r"^<!-- D124: (.*) -->$", text, re.MULTILINE)
    if len(marken) != 1 or not MARKETING_VERSION_ORDNER.fullmatch(marken[0]):
        raise ValueError(f"{readme.name}: genau eine D124-Markierung mit Major.Minor erforderlich")
    linie = marken[0]
    if f"]({linie}/)" not in text:
        raise ValueError("D124: Marketinglinie und aktiver README-Link widersprechen sich")
    return linie


def marketingfehler(rel, linie):
    if rel == ("README.md",) or rel == ("Archiv", "README.md"):
        return None
    historisch = rel[0] == "Archiv"
    teile = rel[1:] if historisch else rel
    if len(teile) < 2 or not MARKETING_VERSION_ORDNER.fullmatch(teile[0]):
        return "Nur README.md und Versionsordner <Major.Minor> bzw. Archiv/<Major.Minor> zulässig"
    ordner = teile[0]
    if historisch and ordner == linie:
        return f"Aktive Marketinglinie {linie} darf nicht zugleich im Archiv liegen"
    if not historisch and linie and ordner != linie:
        return f"Nur {linie} ist aktiv. Altstände nach Archiv/{ordner}/"
    treffer = MARKETING_DATEI_VERSION.match(teile[-1])
    if treffer and treffer.group(1) != ordner:
        return f"Dateiversion {treffer.group(1)} passt nicht zum Marketingordner {ordner}"
    if not historisch and not treffer and not MARKETING_VORSCHAUBILD.match(teile[-1]):
        return f"In {ordner}/ nur glide-{ordner}-* und github-social-preview-<de|en>.png zulässig"
    return None


def befunde(eintraege, aktuell=None, *, marketinglinie=None):
    """Regelverstöße für versionierte Dateien.

    `eintraege`: Folge von (Pfad relativ zur Ablage mit `/`, Größe in Bytes).
    `aktuell`: Inhalt von VERSION; zählt mit, auch wenn noch nichts dazu liegt.
    Liefert eine Liste von (Regel, Pfad, Erläuterung).
    """
    eintraege = list(eintraege)
    produktlinie = versionslinie(aktuell)
    linie = marketinglinie or produktlinie
    if aktuell and not produktlinie:
        raise ValueError("VERSION enthält keine gültige Produktlinie")
    if marketinglinie and produktlinie and als_tupel(marketinglinie) > als_tupel(produktlinie):
        raise ValueError("Marketinglinie liegt vor der Produktentwicklung")
    archiv = neueste_versionen(eintraege, aktuell)
    bilder = neueste_versionen(eintraege, aktuell, BILDER_VERSIONEN)
    funde = []
    for pfad, groesse in eintraege:
        teile = PurePosixPath(pfad).parts
        endung = PurePosixPath(pfad).suffix.lower()
        version = pfadversion(pfad)
        if endung == ".fetch":
            funde.append(("Fehlrest", pfad, "Rest einer abgebrochenen Übertragung"))
        if (endung in DATENFORMATE and pfad.startswith(ARCHIVBEREICHE)
                and any(teil.lower() == "archiv" for teil in teile)):
            funde.append(("Archivkopie", pfad, "Vorfassungen trägt Git; keine Kopie im Archivordner"))
        qa_geschuetzt = QA_ORDNER.match(pfad) and version in GESCHUETZTE_QA_VERSIONEN
        if (version and version not in archiv and pfad not in DAUERHAFT
                and pfad not in GESCHUETZTE_REFERENZEN and not qa_geschuetzt):
            funde.append(("Archivalter", pfad, f"{version} liegt vor den {ARCHIV_VERSIONEN} neuesten Versionen"))
        elif QA_ORDNER.match(pfad) and BILDORDNER & set(teile[:-1]) and endung == ".png":
            if "fenster" in teile[:-1] and als_tupel(version) > FENSTERBILDER_BIS:
                funde.append(("Fensterbilder", pfad, "Bildschirmfotos der Vollprüfung bleiben lokal"))
            elif version not in bilder:
                funde.append(("Fensterbilder", pfad,
                              f"{version} liegt vor den {BILDER_VERSIONEN} neuesten Versionen"))
        if groesse > GRENZE_MB * 1024 * 1024:
            funde.append(("Dateigröße", pfad, f"{groesse / 1048576:.0f} MB über {GRENZE_MB} MB"))
        if pfad.startswith(MARKETINGBEREICH):
            rel = teile[len(PurePosixPath(MARKETINGBEREICH).parts):]
            grund = marketingfehler(rel, linie)
            if grund:
                funde.append(("Marketingablage", pfad, grund))
        if pfad.startswith(LOGO_BEREICH):
            rel = PurePosixPath(pfad[len(LOGO_BEREICH):]).parts
            if len(rel) == 1 and rel[0].lower() != "readme.md":
                funde.append(("Grafikablage", pfad,
                              "Keine losen Logo-Dateien direkt unter 20_Grafik_Master/01_Logo/; "
                              "aktive Master nach svg/, Altstände nach Archiv/"))
            elif len(rel) >= 2 and rel[0].casefold() == "exporte" and rel[-1].casefold().startswith("2026-glide-logo"):
                funde.append(("Grafikablage", pfad,
                              "Überholte D62-Logo-Exporte gehören nach 20_Grafik_Master/01_Logo/Archiv/"))
        if ARBEITSVORBEREITUNG_BILDER.fullmatch(pfad):
            funde.append(("Grafikablage", pfad,
                          "Keine losen Bilddateien direkt unter 00_Arbeitsvorbereitung/; "
                          "in passenden Fach- oder Archivordner legen"))
    return funde


def aktuelle_version(ablage=ABLAGE):
    pfad = ablage / QUELLBAUM / "VERSION"
    return pfad.read_text(encoding="utf-8").strip() if pfad.is_file() else None


def versionierte_dateien(ablage=ABLAGE):
    """(Pfad, Größe) aller versionierten Dateien; None ohne Git-Arbeitsstand."""
    try:
        roh = subprocess.run(["git", "ls-files", "-z"], cwd=ablage, capture_output=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None
    eintraege = []
    for name in filter(None, roh.split(b"\0")):
        pfad = name.decode("utf-8", "surrogateescape")
        datei = ablage / pfad
        if (pfad.startswith((MARKETINGBEREICH, LOGO_BEREICH))
                or ARBEITSVORBEREITUNG_BILDER.fullmatch(pfad)):
            if datei.is_symlink():
                raise ValueError(f"D124: symbolischer Link im Grafikbestand: {pfad}")
            if not datei.is_file():
                raise ValueError(f"D124: versionierte Grafikdatei fehlt: {pfad}")
        if datei.is_file():
            eintraege.append((pfad, datei.stat().st_size))
    return eintraege


def zusammenfassung(eintraege, funde):
    gesamt = sum(groesse for _, groesse in eintraege) / 1048576
    text = f"{len(eintraege)} versionierte Dateien, {gesamt:.0f} MB"
    if not funde:
        return (text + f"; keine Archivkopien, Fehlreste, Dateien über {GRENZE_MB} MB, "
                f"Marketing-/Grafikablage getrennt (D124), Archive und "
                f"Nachweise nur der {ARCHIV_VERSIONEN} neuesten, Fensterbilder nur der "
                f"{BILDER_VERSIONEN} neuesten Versionen; ausdrücklich geschützte QA-Stände und Referenzfixtures bleiben erhalten")
    regeln = sorted({regel for regel, _, _ in funde})
    return (text + f"; {len(funde)} Funde ({', '.join(regeln)}): "
            + ", ".join(f"{pfad} ({grund})" for _, pfad, grund in funde[:5])
            + (" …" if len(funde) > 5 else "")
            + ("; kürzen mit scripts/pflege/ablage_kuerzen.py"
               if {"Archivalter", "Fensterbilder"} & set(regeln) else ""))


def pruefe_arbeitsstand(eintraege):
    version = aktuelle_version()
    if not version:
        raise ValueError("D124: VERSION fehlt")
    linie = aktive_marketinglinie()
    funde = befunde(eintraege, version, marketinglinie=linie)
    if not any(pfad.startswith(MARKETINGBEREICH + linie + "/") for pfad, _ in eintraege):
        funde.append(("Marketingablage", MARKETINGBEREICH + linie, "Aktive Linie fehlt im Git-Index"))
    return funde


def main():
    try:
        eintraege = versionierte_dateien()
        if eintraege is not None:
            funde = pruefe_arbeitsstand(eintraege)
    except ValueError as fehler:
        print(fehler, file=sys.stderr)
        return 1
    if eintraege is None:
        print("Hinweis: kein Git-Arbeitsstand; versionierte Dateien nicht ermittelbar")
        return 0
    print(zusammenfassung(eintraege, funde))
    return 1 if funde else 0


if __name__ == "__main__":
    sys.exit(main())
