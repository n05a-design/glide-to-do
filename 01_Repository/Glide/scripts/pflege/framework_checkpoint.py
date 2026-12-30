# SPDX-License-Identifier: MPL-2.0
"""Lokaler, eindeutig identifizierter Framework-Checkpoint (E01, Glide Ecosystem).

Übernimmt `glide_shell` und `glide_bento` mit dem vorhandenen Übernahmewerkzeug
(`shell_uebernehmen.py --mit-bento`) in einen Ordner außerhalb der
Arbeitskopie und legt daneben `CHECKPOINT.json` mit:

- Shell- und Bento-Version, Glide-Systemversion, App-Version,
- Ausgangscommit und Prüfsumme der lokalen, noch nicht committeten
  Framework-Abweichungen (`git diff HEAD` der Frameworkordner plus
  unversionierte Dateien darin) – ein uncommitteter Stand ist so nicht nur
  über HEAD identifiziert,
- Dateimanifest (Pfad, Größe, SHA-256) aller Checkpoint-Dateien,
- Snapshot-Kennung = SHA-256 über Commit, Abweichungsprüfsumme und Manifest,
- öffentliche Schnittstellen je Modul (Klassen und Funktionen ohne `_`),
- Kompatibilitätsangaben (Shell-Mindestversion von Bento, `SHELL_COMPAT_SINCE`),
- bekannte Einschränkungen,
- seit E02: die Übernahmewerkzeuge (`tools/`), den Schnittstellenvergleich zur
  Fassung der Folgeprojekte (`interface_changes`, Standard Shell 0.6.2 aus
  `7dcd8dc0`) und – mit `--ergebnisse DATEI` – die Prüfergebnisse des Laufs.

Ein festgelegter Commit und eine unveränderte Quelle verwenden Git-Blob-Bytes.
Ein Entwicklungscheckpoint mit lokalen Änderungen hält die Arbeitsbaumbytes fest.

Der Checkpoint enthält keine Nutzerdaten, Sicherungen, Berichte oder
Referenzbilder; nur Framework-Quellen, ihre Verträge und den Lizenztext.
`--pruefen <Ordner>` berechnet Manifest und Kennung neu und vergleicht.

Manifestreihenfolge (Format-Version 2): Die Einträge sind nach dem relativen
POSIX-Pfad in Unicode-Codepunktreihenfolge sortiert (`manifest_order`
`posix-path-codepoint`). Damit erzeugen Windows, macOS und Linux für dieselben
Bytes dieselbe Snapshot-Kennung. Version-1-Checkpoints ohne `manifest_order`
sortierten nach `pathlib`-Vergleich des erzeugenden Systems (Windows:
Pfadteile ohne Groß-/Kleinschreibung, POSIX: Pfadteile mit). Ihre Kennungen
(z. B. E07 `75ec9e4f…`, Folgeprojekte `8a63d166…`) bleiben auf jedem System
prüfbar: `--pruefen` erkennt die gespeicherte Altreihenfolge und rechnet die
Kennung über genau diese Reihenfolge nach. Neue Checkpoints entstehen nur noch
in Version 2.

    python3 -B scripts/pflege/framework_checkpoint.py <Zielordner>
    python3 -B scripts/pflege/framework_checkpoint.py --commit <Rev> <Zielordner>
    python3 -B scripts/pflege/framework_checkpoint.py --pruefen <Zielordner>
    python3 -B scripts/pflege/framework_checkpoint.py <Ziel> --basis 7dcd8dc0 --ergebnisse pruefung.json
"""
from __future__ import annotations

import argparse
import ast
import datetime as _dt
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
FRAMEWORKS = ("glide_shell", "glide_bento")
NAME = "CHECKPOINT.json"
FORMAT_VERSION = 2
REIHENFOLGE = "posix-path-codepoint"
# Version 1 kannte kein Feld `manifest_order`; je nach erzeugendem System galt eine dieser Reihenfolgen.
ALT_REIHENFOLGEN = {
    "windows-path-casefold": lambda pfad: [teil.lower() for teil in pfad.split("/")],
    "posix-path-parts": lambda pfad: pfad.split("/"),
}
REIHENFOLGEN = {REIHENFOLGE: lambda pfad: pfad, **ALT_REIHENFOLGEN}
EINSCHRAENKUNGEN = [
    "Lokaler Entwicklungscheckpoint, keine Veröffentlichung; Quelle kann ein uncommitteter Arbeitsbaum sein (siehe source_has_local_changes).",
    "Automatisch geprüft in Glide unter Linux, Windows und macOS mit künstlichen Daten; Windows-Skalierung und "
    "Bildschirmleser sind nicht persönlich abgenommen.",
    "Shell vor 1.0: öffentliche Schnittstellen können sich bis zur Stabilisierung nach E03 noch kompatibel erweitern.",
    "In Glide produktiv: WorkspaceHost, SearchField, Fenstergeometrie, Softwarekatalog, Symbolauswahl, SettingsView, "
    "Projektübersicht mit Bento-Diagrammen; nur Galerie und Referenzhosts: Toolbar, ThemeProvider, TaskQueue.",
    "Leistung: gemessen nur in Glide und neutralen Hosts; kein Nachweis für STEPS oder Chess & Chains.",
]
PFLICHT_WERKZEUGE = ("scripts/pflege/shell_uebernehmen.py", "scripts/pflege/framework_checkpoint.py")
QA_WERKZEUG = "scripts/qa/glide_layout_qa.py"
QA_PFLICHT_AB_SHELL = (0, 27, 0)
WERKZEUGE = (*PFLICHT_WERKZEUGE, QA_WERKZEUG)
BASIS = "7dcd8dc0"  # Shell 0.6.2 der Folgeprojekte (laut SHELL_MANIFEST.json von STEPS und Chess & Chains, E03 neu geprüft)


def sha(pfad):
    return hashlib.sha256(pathlib.Path(pfad).read_bytes()).hexdigest()


def git(*args, text=True):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, check=True, text=text).stdout


def konstante(datei, name):
    for knoten in ast.parse(datei.read_text(encoding="utf-8")).body:
        if isinstance(knoten, ast.Assign) and any(isinstance(z, ast.Name) and z.id == name for z in knoten.targets):
            if isinstance(knoten.value, ast.Constant):
                return knoten.value.value
    return None


def _tuple_konstante(datei, name):
    for knoten in ast.parse(datei.read_text(encoding="utf-8")).body:
        if isinstance(knoten, ast.Assign) and any(isinstance(z, ast.Name) and z.id == name for z in knoten.targets):
            if isinstance(knoten.value, (ast.Tuple, ast.List)):
                return [e.value for e in knoten.value.elts if isinstance(e, ast.Constant)]
    return []


def _semver(version_text):
    if not version_text:
        return (0, 0, 0)
    teile = []
    for teil in str(version_text).split(".")[:3]:
        ziffern = "".join(ch for ch in teil if ch.isdigit())
        teile.append(int(ziffern) if ziffern else 0)
    while len(teile) < 3:
        teile.append(0)
    return tuple(teile)


def _qa_werkzeug_fuer_stand(commit, lokal, shell_version):
    """Bestimmt revisionsgebunden, ob das portierbare QA-Modul im Quellstand liegt."""
    if lokal:
        vorhanden = (REPO / QA_WERKZEUG).is_file()
    else:
        vorhanden = bool(git("ls-tree", "--name-only", commit, QA_WERKZEUG).strip())
    if not vorhanden and _semver(shell_version) >= QA_PFLICHT_AB_SHELL:
        raise SystemExit(
            f"Pflichtdatei {QA_WERKZEUG} fehlt im Quellstand {commit[:12]} (Shell {shell_version})"
        )
    return QA_WERKZEUG if vorhanden else None


def abweichung():
    """Erfasst Änderungen an allen Eingaben, die der Checkpoint übernimmt."""
    pfade = [*(f"src/glide/{f}" for f in FRAMEWORKS), *WERKZEUGE,
             "GLIDE_SYSTEM_VERSION", "VERSION", ":(top,literal)LICENSE"]
    diff = git("diff", "--binary", "HEAD", "--", *pfade, text=False)
    neu = [z for z in git("ls-files", "--others", "--exclude-standard", "--", *pfade).splitlines() if z]
    h = hashlib.sha256(diff)
    for name in sorted(neu):
        h.update(name.encode("utf-8"))
        h.update(bytes.fromhex(sha(REPO / name)))
    return h.hexdigest(), bool(diff) or bool(neu), sorted(neu)


def schnittstellen(paket):
    ergebnis = {}
    for datei in sorted(paket.glob("*.py")):
        baum = ast.parse(datei.read_text(encoding="utf-8"))
        namen = [k.name for k in baum.body if isinstance(k, (ast.ClassDef, ast.FunctionDef)) and not k.name.startswith("_")]
        if namen:
            ergebnis[f"{paket.name}.{datei.stem}"] = namen
    return ergebnis


def _api(text):
    ergebnis = {}
    for knoten in ast.parse(text).body:
        if isinstance(knoten, (ast.FunctionDef, ast.ClassDef)) and not knoten.name.startswith("_"):
            if isinstance(knoten, ast.ClassDef):
                for teil in knoten.body:
                    if isinstance(teil, ast.FunctionDef) and (not teil.name.startswith("_") or teil.name == "__init__"):
                        a = teil.args
                        ergebnis[f"{knoten.name}.{teil.name}"] = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
                ergebnis.setdefault(knoten.name, [])
            else:
                a = knoten.args
                ergebnis[knoten.name] = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
    return ergebnis


def schnittstellen_vergleich(basis, shell_quelle):
    """Neue, entfernte und geänderte öffentliche Namen der Shell gegenüber Commit `basis`."""
    ergebnis = {"base_commit": None, "base_shell_version": None, "added_modules": [], "removed_modules": [],
                "added": [], "removed": [], "changed": []}
    try:
        commit = git("rev-parse", basis).strip()
        namen = git("ls-tree", "--name-only", commit, "src/glide/glide_shell/").split()
    except subprocess.CalledProcessError:
        ergebnis["error"] = f"commit {basis} not available"
        return ergebnis
    alt = {}
    for name in namen:
        if name.endswith(".py"):
            alt[pathlib.PurePosixPath(name).stem] = _api(git("show", f"{commit}:./{name}"))
    if "__init__" in alt:
        kopf = git("show", f"{commit}:./src/glide/glide_shell/__init__.py")
        for knoten in ast.parse(kopf).body:
            if isinstance(knoten, ast.Assign) and any(getattr(z, "id", "") == "SHELL_VERSION" for z in knoten.targets):
                ergebnis["base_shell_version"] = knoten.value.value
    neu = {d.stem: _api(d.read_text(encoding="utf-8")) for d in sorted(shell_quelle.glob("*.py"))}
    ergebnis["base_commit"] = commit
    ergebnis["added_modules"] = sorted(set(neu) - set(alt))
    ergebnis["removed_modules"] = sorted(set(alt) - set(neu))
    for modul in sorted(set(alt) & set(neu)):
        for name, parameter in alt[modul].items():
            if name not in neu[modul]:
                ergebnis["removed"].append(f"{modul}.{name}")
            elif neu[modul][name][:len(parameter)] != parameter:
                ergebnis["changed"].append(f"{modul}.{name}: {parameter} -> {neu[modul][name]}")
        ergebnis["added"] += [f"{modul}.{n}" for n in sorted(set(neu[modul]) - set(alt[modul]))]
    return ergebnis


def manifest(ziel, reihenfolge=REIHENFOLGE):
    """Manifest aller Checkpoint-Dateien in einer plattformunabhängigen Reihenfolge.

    Sortiert wird ausschließlich über den relativen POSIX-Pfad als Zeichenkette,
    nie über `pathlib`-Vergleiche (die unter Windows Groß-/Kleinschreibung ignorieren).
    """
    eintraege = [{"path": datei.relative_to(ziel).as_posix(), "size": datei.stat().st_size, "sha256": sha(datei)}
                 for datei in ziel.rglob("*") if datei.is_file() and datei.name != NAME]
    schluessel = REIHENFOLGEN[reihenfolge]
    return sorted(eintraege, key=lambda e: (schluessel(e["path"]), e["path"]))


def gespeicherte_reihenfolge(daten, eintraege):
    """Reihenfolge, in der `daten["files"]` vorliegt, oder None.

    Version 2 nennt sie in `manifest_order`. Für Version 1 wird geprüft, ob die
    gespeicherte Liste einer der historischen Reihenfolgen der aktuell
    gefundenen Einträge entspricht (Windows zuerst, weil E07 dort entstand).
    """
    if "manifest_order" in daten:
        return daten["manifest_order"] if daten["manifest_order"] in REIHENFOLGEN else None
    gespeichert = [e.get("path") for e in daten.get("files", [])]
    for name, schluessel in ALT_REIHENFOLGEN.items():
        if gespeichert == [e["path"] for e in sorted(eintraege, key=lambda e: (schluessel(e["path"]), e["path"]))]:
            return name
    return None


def kennung(commit, abw, eintraege):
    h = hashlib.sha256(f"{commit}\n{abw}\n".encode("utf-8"))
    for e in eintraege:
        h.update(f"{e['path']}\t{e['sha256']}\n".encode("utf-8"))
    return h.hexdigest()


def erstellen(ziel, basis=BASIS, ergebnisse=None, revision=None):
    ziel = pathlib.Path(ziel).resolve()
    if ziel == REPO or REPO in ziel.parents or REPO.parents[1] in ziel.parents:
        raise SystemExit("Zielordner muss außerhalb der Arbeitskopie liegen")
    if ziel.exists() and any(ziel.iterdir()):
        raise SystemExit(f"{ziel} ist nicht leer")
    if revision is None:
        commit = git("rev-parse", "HEAD").strip()
        abw, lokal, neu = abweichung()
    else:
        commit = git("rev-parse", "--verify", "--end-of-options", f"{revision}^{{commit}}").strip()
        abw, lokal, neu = hashlib.sha256(b"").hexdigest(), False, []

    def quellbytes(rel):
        if lokal:
            return (REPO / rel).read_bytes()
        return git("show", f"{commit}:./{rel}", text=False)

    quelle = ziel / "src"
    quelle.mkdir(parents=True)
    quelloption = ["--unsauber-erlauben"] if lokal else ["--commit", commit]
    lauf = subprocess.run([sys.executable, "-B", str(REPO / WERKZEUGE[0]), "--mit-bento",
                           *quelloption, str(quelle)], capture_output=True, text=True)
    if lauf.returncode != 0:
        shutil.rmtree(ziel, ignore_errors=True)
        raise SystemExit("Übernahme fehlgeschlagen:\n" + lauf.stdout[-2000:] + lauf.stderr[-2000:])
    shell_quelle, bento_quelle = (quelle / paket for paket in FRAMEWORKS)
    shell_kopf = shell_quelle / "__init__.py"
    bento_kopf = bento_quelle / "__init__.py"
    shell_version = konstante(shell_kopf, "SHELL_VERSION")
    qa_rel = _qa_werkzeug_fuer_stand(commit, lokal, shell_version)
    aktive_werkzeuge = (*PFLICHT_WERKZEUGE, qa_rel) if qa_rel else PFLICHT_WERKZEUGE
    werkzeuge = ziel / "tools"
    werkzeuge.mkdir()
    for rel in aktive_werkzeuge:
        (werkzeuge / pathlib.Path(rel).name).write_bytes(quellbytes(rel))
    eintraege = manifest(ziel)
    qa_info = (
        {
            "module": f"tools/{pathlib.Path(qa_rel).name}",
            "version": konstante(werkzeuge / pathlib.Path(qa_rel).name, "QA_CONTRACT_VERSION"),
            "supported_error_classes": _tuple_konstante(werkzeuge / pathlib.Path(qa_rel).name, "SUPPORTED_ERROR_CLASSES"),
            "exports": _tuple_konstante(werkzeuge / pathlib.Path(qa_rel).name, "__all__"),
        }
        if qa_rel
        else None
    )
    daten = {
        "format": "glide-framework-checkpoint", "version": FORMAT_VERSION,
        "manifest_order": REIHENFOLGE,
        "created": _dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "shell_version": shell_version,
        "shell_compat_since": konstante(shell_kopf, "SHELL_COMPAT_SINCE"),
        "bento_version": konstante(bento_kopf, "BENTO_VERSION"),
        "bento_shell_min_version": konstante(bento_kopf, "SHELL_MIN_VERSION"),
        "glide_system_version": quellbytes("GLIDE_SYSTEM_VERSION").decode("utf-8").strip(),
        "glide_app_version": quellbytes("VERSION").decode("utf-8").strip(),
        "source_commit": commit,
        "source_byte_contract": "working-tree" if lokal else "git-blobs",
        "source_has_local_changes": lokal,
        "local_changes_sha256": abw,
        "local_new_files": [n.split("src/glide/", 1)[-1] for n in neu],
        "files": eintraege,
        "public_interfaces": {**schnittstellen(shell_quelle), **schnittstellen(bento_quelle)},
        "contracts": ["src/glide_shell/DESIGN_RICHTLINIEN.md", "src/glide_shell/KI_MIGRATION_BESTEHENDE_ANWENDUNG.md",
                      "src/glide_shell/AI_MIGRATION_EXISTING_APPS.md", "src/glide_shell/AKTUALISIERUNG.md",
                      "src/glide_shell/UPDATING.md", "src/glide_bento/BENTO_DESIGN_CONTRACT.md"],
        "tools": [f"tools/{pathlib.Path(rel).name}" for rel in aktive_werkzeuge],
        "qa_interface": qa_info,
        "compatibility": {"shell_compat_since": konstante(shell_kopf, "SHELL_COMPAT_SINCE"),
                          "bento_requires_shell": konstante(bento_kopf, "SHELL_MIN_VERSION"),
                          "data_formats_changed": False},
        "interface_changes": schnittstellen_vergleich(basis, shell_quelle) if basis else None,
        "verification": json.loads(pathlib.Path(ergebnisse).read_text(encoding="utf-8")) if ergebnisse else None,
        "known_limitations": EINSCHRAENKUNGEN,
    }
    daten["snapshot_id"] = kennung(commit, abw, eintraege)
    (ziel / NAME).write_bytes((json.dumps(daten, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return daten


def pruefen(ziel):
    ziel = pathlib.Path(ziel)
    daten = json.loads((ziel / NAME).read_text(encoding="utf-8"))
    version = daten.get("version")
    if type(version) is not int or version not in (1, FORMAT_VERSION):
        return daten, [f"unbekannte Checkpoint-Formatversion: {version!r}"]
    if version == FORMAT_VERSION and daten.get("manifest_order") != REIHENFOLGE:
        return daten, [f"unbekannte Manifestreihenfolge für Format {version}: {daten.get('manifest_order')!r}"]
    if version == 1 and "manifest_order" in daten:
        return daten, ["Format 1 darf kein manifest_order enthalten"]
    reihenfolge = gespeicherte_reihenfolge(daten, manifest(ziel))
    daten["_manifest_order_verified"] = reihenfolge
    eintraege = manifest(ziel, reihenfolge or REIHENFOLGE)
    fehler = []
    if eintraege != daten["files"]:
        alt = {e["path"]: e for e in daten["files"]}
        neu = {e["path"]: e for e in eintraege}
        fehler += [f"abweichend: {p}" for p in sorted(set(alt) | set(neu)) if alt.get(p) != neu.get(p)]
        if not fehler:
            fehler.append("Manifest enthält eine abweichende Reihenfolge oder doppelte Einträge")
    if kennung(daten["source_commit"], daten["local_changes_sha256"], eintraege) != daten["snapshot_id"]:
        fehler.append("Snapshot-Kennung stimmt nicht")
    return daten, fehler


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("ziel")
    parser.add_argument("--pruefen", action="store_true")
    parser.add_argument("--commit", metavar="REV", help="Checkpoint bytegenau aus diesem Git-Commit erzeugen")
    parser.add_argument("--basis", default=BASIS, help="Commit der Shell-Fassung der Folgeprojekte für den Schnittstellenvergleich")
    parser.add_argument("--ergebnisse", help="JSON-Datei mit Prüfergebnissen, die in CHECKPOINT.json aufgenommen werden")
    args = parser.parse_args(argv)
    if args.pruefen:
        daten, fehler = pruefen(args.ziel)
        for f in fehler:
            print(f)
        reihenfolge = daten.get("_manifest_order_verified")
        art = (f"Format {daten.get('version')} · Reihenfolge {reihenfolge}"
               + (" (Altkennung)" if reihenfolge in ALT_REIHENFOLGEN else "") if reihenfolge else f"Format {daten.get('version')}")
        print(f"Checkpoint {daten['snapshot_id'][:16]} · Shell {daten['shell_version']} · Bento {daten['bento_version']} · {art} · "
              + ("unverändert" if not fehler else f"{len(fehler)} Abweichung(en)"))
        return 1 if fehler else 0
    daten = erstellen(args.ziel, args.basis, args.ergebnisse, args.commit)
    print(f"Checkpoint {daten['snapshot_id'][:16]} · Shell {daten['shell_version']} · Bento {daten['bento_version']} · "
          f"Commit {daten['source_commit'][:12]} · lokale Framework-Abweichungen: {'ja' if daten['source_has_local_changes'] else 'nein'} · "
          f"{len(daten['files'])} Dateien")
    return 0


if __name__ == "__main__":
    sys.exit(main())
