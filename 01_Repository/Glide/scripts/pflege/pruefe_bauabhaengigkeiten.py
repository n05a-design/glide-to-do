# SPDX-License-Identifier: MPL-2.0
"""Bauabhängigkeiten, Lizenzbestand und Paketierungspins gemeinsam prüfen.

Die kanonischen Quellen bleiben unverändert: `requirements/build-*.txt` (Pins und
Hashes), `packaging/paket/lizenzen/macos/manifest.json` (Originalbelege) und die
Liste `BUILD` in den beiden Lizenzwerkzeugen. Dieses Werkzeug führt keine weitere
Versionsliste, es leitet die Abhängigkeitsmatrix daraus ab.

    python3 -B scripts/pflege/pruefe_bauabhaengigkeiten.py            # offline prüfen
    python3 -B scripts/pflege/pruefe_bauabhaengigkeiten.py --matrix   # Matrix ausgeben
    python3 -B scripts/pflege/pruefe_bauabhaengigkeiten.py --artefakte
    python3 -B scripts/pflege/pruefe_bauabhaengigkeiten.py --artefakte --schreiben

Standardmäßig wird nur gelesen. `--artefakte` fragt PyPI ab, vergleicht die
Hashes aller Pins (beide Plattformen) mit den Originaldateien, lädt je Paket das
Wheel, prüft dessen SHA-256 gegen den Pin und vergleicht die Menge der
LICENSE-/COPYING-/NOTICE-Dateien mit dem Manifest: Fehlende, geänderte und neu
hinzugekommene Belege sind Befunde. `--schreiben` (nur mit `--artefakte`) führt
ausschließlich Version und Quelle der Manifesteinträge nach, und nur wenn alle
Pakete vollständig geprüft sind: Ein Fehler bei irgendeinem Paket verhindert jede
Änderung. Geschrieben wird einmal, atomar. Danach wird das Repository erneut
offline geprüft; der Exitcode (0 oder 1) beschreibt diesen Endzustand. Ein
geänderter Beleg wird gemeldet und nie selbst übernommen. Es wird nichts
ausgeführt, was aus einem Paket stammt; Wheels werden nur als ZIP gelesen.

`--wurzel ORDNER` prüft einen anderen Glide-Baum, `--spiegel ORDNER` liest statt
PyPI einen lokalen Ordner im PyPI-Aufbau (`pypi/<name>/<version>/json`,
`files/<Dateiname>`); beides dient den Regressionstests ohne Netzwerk.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PAKET = ROOT / "packaging" / "paket"
MANIFEST = PAKET / "lizenzen" / "macos" / "manifest.json"
REQUIREMENTS = {"macos": ROOT / "requirements" / "build-macos.txt",
                "windows": ROOT / "requirements" / "build-windows.txt"}
LICENSE_NAMES = ("LICENSE", "COPYING", "NOTICE")


def set_root(root):
    """Auf einen anderen Glide-Baum zeigen (Regressionstests mit synthetischen Beständen)."""
    global ROOT, PAKET, MANIFEST, REQUIREMENTS
    ROOT = Path(root).resolve()
    PAKET = ROOT / "packaging" / "paket"
    MANIFEST = PAKET / "lizenzen" / "macos" / "manifest.json"
    REQUIREMENTS = {"macos": ROOT / "requirements" / "build-macos.txt",
                    "windows": ROOT / "requirements" / "build-windows.txt"}


def parse_requirements(path):
    """Name -> (Version, Hashmenge); verlangt --require-hashes und mindestens einen Hash je Pin."""
    text = Path(path).read_text(encoding="utf-8")
    problems, pins, current = [], {}, None
    if "--require-hashes" not in text:
        problems.append(Path(path).name + ": --require-hashes fehlt")
    for line in text.splitlines():
        found = re.match(r"^([A-Za-z0-9_.-]+)==(\S+?)(?:\s*\\)?$", line.strip())
        if found:
            current = found.group(1).lower()
            pins[current] = (found.group(2), set())
            continue
        digest = re.search(r"--hash=sha256:(\S+?)(?:\s*\\)?$", line.strip())
        if digest and current:
            if not re.fullmatch("[0-9a-f]{64}", digest.group(1)):
                problems.append(f"{Path(path).name}: ungültiger Hash bei {current}")
            pins[current][1].add(digest.group(1))
        elif line.strip() and not line.lstrip().startswith("#") and not line.startswith("--"):
            problems.append(f"{Path(path).name}: nicht gebundene Zeile: {line.strip()[:60]}")
    for name, (version, hashes) in pins.items():
        if not hashes:
            problems.append(f"{Path(path).name}: {name}=={version} ohne Hash")
    return pins, problems


def build_names(script):
    """Die Distributionsliste BUILD eines Lizenzwerkzeugs (Dict-Schlüssel oder Tupel)."""
    source = Path(script).read_text(encoding="utf-8")
    block = re.search(r"^BUILD\s*=\s*([({].*?[)}])\s*$", source, re.S | re.M)
    if not block:
        return []
    body = block.group(1)
    names = re.findall(r"['\"]([A-Za-z0-9_.-]+)['\"]\s*:", body) if body.startswith("{") \
        else re.findall(r"['\"]([A-Za-z0-9_.-]+)['\"]", body)
    return list(dict.fromkeys(names))


def manifest_components():
    return {record["name"]: record for record in json.loads(MANIFEST.read_text(encoding="utf-8"))["components"]}


def label_of(distribution):
    return {"pyinstaller": "PyInstaller", "pyinstaller-hooks-contrib": "PyInstaller-Hooks"}.get(distribution, distribution)


def matrix():
    """Je Paket: Pin, Plattformen, Hashanzahl, Manifest, Lizenzdateien."""
    pins = {platform: parse_requirements(path)[0] for platform, path in REQUIREMENTS.items()}
    components = manifest_components()
    rows = {}
    for platform, table in pins.items():
        for name, (version, hashes) in table.items():
            row = rows.setdefault(name, {"name": name, "pins": {}, "platforms": [], "hashes": {}})
            row["pins"][platform] = version
            row["platforms"].append(platform)
            row["hashes"][platform] = len(hashes)
    for name, row in rows.items():
        record = components.get(label_of(name))
        row["manifest"] = record and record["version"]
        row["license_files"] = sorted(record["files"]) if record else []
    return rows


def problems():
    found = []
    pins = {}
    for platform, path in REQUIREMENTS.items():
        pins[platform], issues = parse_requirements(path)
        found += issues
    for name in sorted(set(pins["macos"]) & set(pins["windows"])):
        if pins["macos"][name] != pins["windows"][name]:
            found.append(f"{name}: gemeinsamer Pin weicht zwischen macOS und Windows ab "
                         f"({pins['macos'][name][0]} / {pins['windows'][name][0]}), oder die Hashes unterscheiden sich")
    document = json.loads(MANIFEST.read_text(encoding="utf-8"))
    names = [record["name"] for record in document["components"]]
    found += [f"Manifest: Komponente {n} mehrfach" for n in sorted({n for n in names if names.count(n) > 1})]
    owners = {}
    build_labels = {label_of(n) for n in build_names(PAKET / "lizenzen_vorbereiten_macos.py")}
    for record in document["components"]:
        if record["name"] in build_labels:
            for file_name in record["files"]:
                owners.setdefault(file_name, []).append(record["name"])
    found += [f"Manifest: Lizenzdatei {f} gehört zu mehreren Bauabhängigkeiten ({', '.join(o)})"
              for f, o in sorted(owners.items()) if len(o) > 1]
    components = manifest_components()
    windows_build = build_names(PAKET / "lizenzen_vorbereiten_windows.py")
    mac_build = build_names(PAKET / "lizenzen_vorbereiten_macos.py")
    if not windows_build or not mac_build:
        found.append("BUILD-Liste eines Lizenzwerkzeugs nicht lesbar")
    for name in windows_build:
        if name not in pins["windows"]:
            found.append(f"{name}: in BUILD (Windows), aber nicht in build-windows.txt gepinnt")
    for name in mac_build:
        if name not in pins["macos"]:
            found.append(f"{name}: in BUILD (macOS), aber nicht in build-macos.txt gepinnt")
        record = components.get(label_of(name))
        if record is None:
            found.append(f"{name}: kein Manifesteintrag")
            continue
        if record["version"] != pins["macos"].get(name, ("?",))[0]:
            found.append(f"{name}: Manifest {record['version']} ≠ Pin {pins['macos'].get(name, ('?',))[0]}")
        pinned = pins["macos"].get(name, ("?",))[0]
        if record["source"] != f"https://pypi.org/project/{name}/{pinned}/":
            found.append(f"{name}: Quelle im Manifest nennt nicht die gepinnte Version")
        for file_name, digest in record["files"].items():
            path = MANIFEST.parent / file_name
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                found.append(f"{name}: Lizenzbeleg {file_name} fehlt oder weicht vom Manifest ab")
    shared_build = set(windows_build) & set(mac_build)
    for name in sorted(shared_build):
        if name not in pins["macos"] or name not in pins["windows"]:
            found.append(f"{name}: gemeinsam gebaut, aber nicht auf beiden Plattformen gepinnt")
    return found


def _open_json(url):
    import ssl
    import urllib.request
    context = ssl.create_default_context()
    with urllib.request.urlopen(url, context=context, timeout=60) as answer:
        return answer.read()


def mirror_fetch(folder):
    """Lokaler Ersatz für PyPI im selben Aufbau (nur für Tests)."""
    folder = Path(folder)

    def fetch(url):
        found = re.fullmatch(r"https://pypi\.org/pypi/([^/]+)/([^/]+)/json", url)
        path = folder / "pypi" / found.group(1) / found.group(2) / "json" if found else folder / "files" / url.rsplit("/", 1)[-1]
        return path.read_bytes()
    return fetch


def license_files(data):
    """Lizenzdateien eines Wheels: Archivpfad -> SHA-256 (nur Lesen als ZIP)."""
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        return {member: hashlib.sha256(archive.read(member)).hexdigest() for member in archive.namelist()
                if ".dist-info/" in member and Path(member).name.upper().startswith(LICENSE_NAMES)}


def previous_licenses(name, version, fetch):
    """Lizenzdateien (SHA-256) der zuletzt belegten Fassung; ohne prüfbares reines Wheel ein ValueError."""
    meta = json.loads(fetch(f"https://pypi.org/pypi/{name}/{version}/json"))
    wheel = next((entry for entry in sorted(meta["urls"], key=lambda e: e["filename"])
                  if entry["filename"].endswith("-none-any.whl") and not entry.get("yanked")), None)
    if wheel is None:
        raise ValueError(f"Vorversion {version} ohne reines Wheel nicht vergleichbar")
    data = fetch(wheel["url"])
    if hashlib.sha256(data).hexdigest() != wheel["digests"]["sha256"]:
        raise ValueError(f"Wheel der Vorversion {version} passt nicht zu seinem PyPI-Hash")
    return set(license_files(data).values())


def check_artifacts(fetch=_open_json):
    """Alle Pins gegen PyPI prüfen. Ändert nichts; liefert (Plan, Fehler, Manifeständerungen)."""
    pins = {platform: parse_requirements(path)[0] for platform, path in REQUIREMENTS.items()}
    plan, errors, updates = [], [], {}
    components = manifest_components()
    checked = {}
    for platform, table in sorted(pins.items()):
        for name, (version, hashes) in sorted(table.items()):
            try:
                if (name, version) not in checked:
                    checked[(name, version)] = json.loads(fetch(f"https://pypi.org/pypi/{name}/{version}/json"))
                meta = checked[(name, version)]
                files = {entry["filename"]: entry for entry in meta["urls"] if not entry.get("yanked")}
                official = {entry["digests"]["sha256"] for entry in files.values()}
                if official != hashes:
                    errors.append(f"{name}=={version} ({platform}): Hashes im Pin weichen von PyPI ab "
                                  f"(nur Pin: {sorted(hashes - official)}, nur PyPI: {sorted(official - hashes)})")
                    continue
                record = components.get(label_of(name))
                if platform != "macos" or record is None:
                    continue
                wheel = next((entry for filename, entry in sorted(files.items()) if filename.endswith("-none-any.whl")), None)
                if wheel is None:
                    plan.append((name, record["version"], version, "kein reines Wheel: Lizenzbeleg nur aus dem Quellpaket manuell prüfbar"))
                    continue
                data = fetch(wheel["url"])
                if hashlib.sha256(data).hexdigest() != wheel["digests"]["sha256"] or wheel["digests"]["sha256"] not in hashes:
                    errors.append(f"{name}=={version}: heruntergeladenes Wheel passt nicht zum gepinnten Hash")
                    continue
                shipped = set(license_files(data).values())
                recorded = set(record["files"].values())
                if not shipped:
                    errors.append(f"{name}=={version}: das Wheel enthält keine Lizenzdatei")
                elif recorded - shipped:
                    errors.append(f"{name}=={version}: eingecheckter Lizenzbeleg fehlt oder ist im Wheel geändert; Original prüfen und manuell übernehmen")
                else:
                    extra = shipped - recorded
                    note = "Lizenzbelege byteidentisch (vollständig)"
                    if record["version"] != version:
                        # Bei einem Versionswechsel zählt jede Lizenzdatei, die gegenüber der zuletzt belegten Fassung neu ist.
                        new_files = extra - previous_licenses(name, record["version"], fetch)
                        if new_files:
                            errors.append(f"{name}=={version}: {len(new_files)} neue oder geänderte Lizenzdatei(en) gegenüber "
                                          f"{record['version']}, die das Manifest nicht kennt; Original prüfen und manuell übernehmen")
                            continue
                    elif extra:
                        note += f"; {len(extra)} gebündelte Drittlizenz(en) im Wheel sind nicht im Manifest (unverändert gegenüber dem belegten Stand)"
                    plan.append((name, record["version"], version, note))
                    if record["version"] != version or record["source"] != f"https://pypi.org/project/{name}/{version}/":
                        updates[record["name"]] = (version, f"https://pypi.org/project/{name}/{version}/")
            except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
                errors.append(f"{name}=={version}: Prüfung nicht möglich ({type(exc).__name__}: {str(exc)[:120]})")
    return plan, errors, updates


def write_manifest(updates):
    """Version und Quelle der Einträge in einem Schritt und atomar nachführen; nichts bei Gleichstand."""
    text = MANIFEST.read_text(encoding="utf-8")
    document = json.loads(text)
    for entry in document["components"]:
        if entry["name"] in updates:
            entry["version"], entry["source"] = updates[entry["name"]]
    new_text = json.dumps(document, indent=2, ensure_ascii=False) + "\n"
    if new_text == text:
        return False
    handle, temporary = tempfile.mkstemp(dir=MANIFEST.parent, prefix=".manifest-", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="") as target:
            target.write(new_text)
        os.replace(temporary, MANIFEST)
    except BaseException:
        if os.path.exists(temporary):
            os.unlink(temporary)
        raise
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--matrix", action="store_true", help="Abhängigkeitsmatrix ausgeben")
    parser.add_argument("--artefakte", action="store_true", help="PyPI-Hashes und Lizenzbelege prüfen (Netzwerk)")
    parser.add_argument("--schreiben", action="store_true", help="mit --artefakte: Version/Quelle im Manifest nachführen")
    parser.add_argument("--wurzel", help="anderer Glide-Baum (Tests)")
    parser.add_argument("--spiegel", help="lokaler Ordner im PyPI-Aufbau statt PyPI (Tests)")
    args = parser.parse_args(argv)
    if args.schreiben and not args.artefakte:
        parser.error("--schreiben ist nur zusammen mit --artefakte erlaubt")
    if args.wurzel:
        set_root(args.wurzel)
    if args.matrix:
        for row in sorted(matrix().values(), key=lambda r: r["name"]):
            print(f"{row['name']:28} {'/'.join(row['platforms']):14} Pin {row['pins']} Manifest {row['manifest']} "
                  f"Hashes {row['hashes']} Belege {row['license_files']}")
    errors = []
    if args.artefakte:
        plan, errors, updates = check_artifacts(mirror_fetch(args.spiegel) if args.spiegel else _open_json)
        for name, old, new, note in plan:
            print(f"Änderungsplan: {name} Manifest {old} → {new}: {note}")
        if args.schreiben:
            if errors:
                print("Manifest unverändert: Die Prüfung hat Fehler ergeben.", file=sys.stderr)
            elif write_manifest(updates):
                print("Manifest geschrieben: " + ", ".join(sorted(updates)))
            else:
                print("Manifest bereits auf dem geprüften Stand.")
    found = problems() + errors  # Endzustand: nach einem Schreiben erneut offline geprüft
    for problem in found:
        print("FEHLER:", problem, file=sys.stderr)
    print("Bauabhängigkeiten: " + ("OK" if not found else f"{len(found)} Befund(e)"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
