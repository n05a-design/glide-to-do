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
Hashes der Pins mit den Originaldateien, lädt je Paket das Wheel, prüft dessen
SHA-256 gegen den Pin und vergleicht den Lizenzbeleg byteweise mit dem
eingecheckten. `--schreiben` ändert ausschließlich Version und Quelle eines
Manifesteintrags, und nur wenn der Lizenzbeleg byteidentisch ist. Ein geänderter
Beleg wird gemeldet und nie selbst übernommen. Es wird nichts ausgeführt, was aus
einem Paket stammt; Wheels werden nur als ZIP gelesen.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PAKET = ROOT / "packaging" / "paket"
MANIFEST = PAKET / "lizenzen" / "macos" / "manifest.json"
REQUIREMENTS = {"macos": ROOT / "requirements" / "build-macos.txt",
                "windows": ROOT / "requirements" / "build-windows.txt"}
LICENSE_NAMES = ("LICENSE", "COPYING", "NOTICE")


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


def check_artifacts(write=False, fetch=_open_json):
    """PyPI-Hashes und Lizenzbelege je macOS-Manifestpaket prüfen; optional Version/Quelle nachführen."""
    pins = parse_requirements(REQUIREMENTS["macos"])[0]
    plan, errors = [], []
    components = manifest_components()
    for name, (version, hashes) in sorted(pins.items()):
        meta = json.loads(fetch(f"https://pypi.org/pypi/{name}/{version}/json"))
        files = {entry["filename"]: entry for entry in meta["urls"] if not entry.get("yanked")}
        official = {entry["digests"]["sha256"] for entry in files.values()}
        if official != hashes:
            errors.append(f"{name}=={version}: Hashes im Pin weichen von PyPI ab "
                          f"(nur Pin: {sorted(hashes - official)}, nur PyPI: {sorted(official - hashes)})")
            continue
        record = components.get(label_of(name))
        if record is None:
            continue
        wheel = next((entry for filename, entry in files.items() if filename.endswith("-none-any.whl")), None)
        if wheel is None:
            plan.append((name, record["version"], version, "kein reines Wheel: Lizenzbeleg nur aus dem Quellpaket manuell prüfbar"))
            continue
        data = fetch(wheel["url"])
        if hashlib.sha256(data).hexdigest() != wheel["digests"]["sha256"] or wheel["digests"]["sha256"] not in hashes:
            errors.append(f"{name}=={version}: heruntergeladenes Wheel passt nicht zum gepinnten Hash")
            continue
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            originals = {Path(member).name: archive.read(member) for member in archive.namelist()
                         if ".dist-info/" in member and Path(member).name.upper().startswith(LICENSE_NAMES)}
        shas = {hashlib.sha256(content).hexdigest() for content in originals.values()}
        same = bool(shas) and all(digest in shas for digest in record["files"].values())
        changed = record["version"] != version
        plan.append((name, record["version"], version, "Lizenzbeleg byteidentisch" if same else "LIZENZBELEG GEÄNDERT"))
        if not same:
            errors.append(f"{name}=={version}: Lizenzbeleg weicht vom eingecheckten ab; Original prüfen und manuell übernehmen")
        elif changed and write:
            document = json.loads(MANIFEST.read_text(encoding="utf-8"))
            for entry in document["components"]:
                if entry["name"] == record["name"]:
                    entry["version"] = version
                    entry["source"] = f"https://pypi.org/project/{name}/{version}/"
            MANIFEST.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return plan, errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--matrix", action="store_true", help="Abhängigkeitsmatrix ausgeben")
    parser.add_argument("--artefakte", action="store_true", help="PyPI-Hashes und Lizenzbelege prüfen (Netzwerk)")
    parser.add_argument("--schreiben", action="store_true", help="mit --artefakte: Version/Quelle im Manifest nachführen")
    args = parser.parse_args(argv)
    if args.matrix:
        for row in sorted(matrix().values(), key=lambda r: r["name"]):
            print(f"{row['name']:28} {'/'.join(row['platforms']):14} Pin {row['pins']} Manifest {row['manifest']} "
                  f"Hashes {row['hashes']} Belege {row['license_files']}")
    found = problems()
    if args.artefakte:
        plan, errors = check_artifacts(write=args.schreiben)
        for name, old, new, note in plan:
            print(f"Änderungsplan: {name} Manifest {old} → {new}: {note}")
        found += errors
    for problem in found:
        print("FEHLER:", problem, file=sys.stderr)
    print("Bauabhängigkeiten: " + ("OK" if not found else f"{len(found)} Befund(e)"))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
