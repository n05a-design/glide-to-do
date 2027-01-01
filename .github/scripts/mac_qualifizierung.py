# SPDX-License-Identifier: MPL-2.0
"""Führt die Schritte des GitHub-Mac-Workflows auf einem eigenen Mac aus und schreibt einen Nachweis.

    python3 -B .github/scripts/mac_qualifizierung.py --stufe paket --runtime <Ordner>
    python3 -B .github/scripts/mac_qualifizierung.py --stufe schnell --plan

Stufen: `schnell` (Einstellungen, Beenden, Startwege), `paket` (dazu Paketbau, Startprobe
und DMG), `voll` (dazu die vollständige native Suite; Fenster nehmen den Fokus).

Liegt wie das Merge-Tor unter `.github/scripts`: CI-Infrastruktur, nicht Glide-Produkt.
Die Befehle stammen aus `.github/workflows/macos-paket.yml` des geprüften Commits, es gibt
keine zweite Schrittliste. Unbekannte Ausdrücke im Workflow brechen ab, statt einen Schritt
stillschweigend auszulassen. Jede Abweichung von GitHub steht im Nachweis:

- Python wird nicht installiert, nur geprüft (Pin aus dem Workflow).
- `--runtime` nutzt einen Ordner mit `tk91-quellen`, `tk91-runtime` und `tk91-lizenzen` weiter
  und liest ihn nur. Ohne Angabe werden die Quellen nach `packaging/runtime/README.md` geholt.
- `macos_desktop.py` ändert den Bildschirmmodus und entfällt deshalb auf eigenen Geräten.

Gearbeitet wird in einem neuen Klon unter `~/gq`; bestehende Ordner werden nie verändert.
Nicht committete Änderungen sind nicht Teil der Prüfung. `--melden` setzt am Commit den
Status „macOS lokal (Nachweis)“ über `gh`. Er ist kein Pflichtcheck und ersetzt den
GitHub-Bau nur auf `entwicklung`, nicht für Main oder Release.

Exitcodes: 0 grün, 1 Schritt rot, 2 Bedienfehler oder ungeeignete Umgebung.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

WORKFLOW = ".github/workflows/macos-paket.yml"
GLIDE = "01_Repository/Glide"
STATUS = "macOS lokal (Nachweis)"
STUFEN = ("schnell", "paket", "voll")
RUNTIME_ORDNER = ("tk91-quellen", "tk91-runtime", "tk91-lizenzen")
QUELLEN = {"tcl": "https://github.com/tcltk/tcl.git", "tk": "https://github.com/tcltk/tk.git",
           "python": "https://github.com/python/cpython.git"}

# Merkmale im Befehl, nicht Namen: Ein umbenannter Schritt bleibt zugeordnet.
INSTALLER = "sudo installer"
RUNTIMEBAU = "baue_runtime.py"
PAKETSCHRITTE = ("baue_und_pruefe_macos.sh", "glide-macos-bau")
DESKTOP = re.compile(r'"\$QA_PYTHON" -B tests/tools/macos_desktop\.py(?:[^\n]*\\\n)+?[^\n]*? -- \\\n\s*')
HOLEN = re.compile(r'^"\$MAC_PYTHON" -B packaging/runtime/hole_runtimequellen\.py[^\n]*\n', re.M)
RUNTIME_NUTZEN = ('test -f "$GLIDE_MQ_RUNTIME/tk91-runtime/runtime-bau.json"\n'
                  'printf \'PYTHONPATH=%s\\n\' "$GLIDE_MQ_RUNTIME/tk91-runtime/python-extension" >> "$GITHUB_ENV"\n')
MKDIR = re.compile(r'^mkdir "\$RUNNER_TEMP/[^"\n]*"\n', re.M)
AUSDRUCK = re.compile(r"\$\{\{\s*(.*?)\s*\}\}")


class Bedienfehler(Exception):
    pass


def lies_workflow(text: str) -> tuple[dict, list[dict]]:
    """Liest nur den im Workflow verwendeten YAML-Ausschnitt: globale `env` und die Schritte."""
    def zuordnung(zeilen: list[str], einzug: int) -> dict:
        werte = {}
        for zeile in zeilen:
            treffer = re.match(rf" {{{einzug}}}([A-Za-z_][\w-]*):\s+(.+)$", zeile)
            if treffer:
                wert = treffer[2].strip()
                werte[treffer[1]] = wert[1:-1] if wert[:1] in "'\"" and wert[-1:] == wert[:1] else wert
        return werte

    kopf, _, rumpf = text.partition("\njobs:\n")
    umgebung = zuordnung(kopf.partition("\nenv:\n")[2].splitlines(), 2)
    schritte = []
    for block in re.split(r"^      - ", rumpf.partition("\n    steps:\n")[2], flags=re.M)[1:]:
        zeilen = ("        " + block).splitlines()
        felder = zuordnung(zeilen, 8)
        schritt = {"name": felder.get("name") or felder.get("uses", ""), "if": felder.get("if", ""),
                   "uses": felder.get("uses", ""), "minuten": int(felder.get("timeout-minutes", 0)), "env": {}, "run": ""}
        for nr, zeile in enumerate(zeilen):
            if zeile == "        env:":
                ende = next((i for i in range(nr + 1, len(zeilen)) if not zeilen[i].startswith(" " * 10)), len(zeilen))
                schritt["env"] = zuordnung(zeilen[nr + 1:ende], 10)
            elif zeile.startswith("        run:"):
                if zeile.strip() != "run: |":
                    raise Bedienfehler(f"Nicht unterstützte Schreibweise in „{schritt['name']}“: {zeile.strip()}")
                ende = next((i for i in range(nr + 1, len(zeilen)) if zeilen[i].strip() and not zeilen[i].startswith(" " * 10)),
                            len(zeilen))
                schritt["run"] = "\n".join(z[10:] for z in zeilen[nr + 1:ende]).rstrip() + "\n"
        if not schritt["run"] and not schritt["uses"]:
            raise Bedienfehler(f"Schritt ohne Befehl: {schritt['name'] or block[:60]!r}")
        schritte.append(schritt)
    if not umgebung or not any(s["run"] for s in schritte):
        raise Bedienfehler(f"{WORKFLOW} ließ sich nicht lesen")
    return umgebung, schritte


def plane(schritte: list[dict], stufe: str, runtime_vorhanden: bool, python311: str) -> tuple[list[dict], list[str]]:
    """Wählt die Schritte der Stufe und passt sie an; gibt (Plan, Abweichungen) zurück."""
    voll = "true" if stufe == "voll" else "false"
    werte = {
        "steps.python311.outputs.python-path": python311,
        "github.event_name == 'workflow_dispatch' && inputs.vollpruefung": voll,
        "inputs.vollpruefung": voll,
    }

    def ersetze(name: str, text: str) -> str:
        def einer(treffer):
            if treffer[1] not in werte:
                raise Bedienfehler(f"Unbekannter Ausdruck in „{name}“: {treffer[0]}")
            return werte[treffer[1]]
        return AUSDRUCK.sub(einer, text)

    plan, abweichungen = [], []
    for schritt in schritte:
        name, befehl = schritt["name"], schritt["run"]
        if not befehl:
            continue  # Checkout, setup-python und Uploads übernimmt dieses Werkzeug
        if INSTALLER in befehl:
            abweichungen.append("Python nicht frisch installiert, vorhandene Fassung gegen den Pin geprüft")
            # Die Ordner dieses Schritts brauchen spätere Schritte; nur sie werden übernommen.
            ordner = "".join(MKDIR.findall(befehl))
            if not ordner:
                raise Bedienfehler(f"Ordner aus „{name}“ nicht gefunden")
            plan.append({"name": "Arbeitsordner anlegen", "run": ersetze(name, ordner), "minuten": 0, "env": {}})
            continue
        # Der lokale Plan setzt keinen separaten Nachtest (Workflow-Standard: keiner).
        if schritt["if"] == "github.event_name == 'workflow_dispatch' && inputs.nachtest == 'langzeit'":
            continue
        if schritt["if"]:
            if "github.event_name == 'workflow_dispatch'" not in schritt["if"] or "inputs.vollpruefung" not in schritt["if"]:
                raise Bedienfehler(f"Unbekannte Bedingung in „{name}“: {schritt['if']}")
            if stufe != "voll":
                continue
        if stufe == "schnell" and any(merkmal in befehl for merkmal in PAKETSCHRITTE):
            continue
        if RUNTIMEBAU in befehl:
            if runtime_vorhanden:
                abweichungen.append("Vorhandene Tcl/Tk-Runtime weiterverwendet, nicht neu gebaut")
                # Erst ab hier, wie auf GitHub: Die Schritte davor prüfen das Original-Tk von python.org.
                plan.append({"name": f"{name} (vorhandene Runtime)", "run": RUNTIME_NUTZEN, "minuten": 0, "env": {}})
                continue
            befehl, anzahl = HOLEN.subn("", befehl)
            if anzahl != 1:
                raise Bedienfehler(f"Quellenabruf in „{name}“ nicht gefunden")
            abweichungen.append("Runtime-Quellen über den dokumentierten Weg für eigene Geräte geholt")
        ohne_desktop = DESKTOP.sub("", befehl)
        if "macos_desktop.py" in ohne_desktop:
            raise Bedienfehler(f"Aufruf von macos_desktop.py in „{name}“ nicht lesbar")
        if ohne_desktop != befehl:
            abweichungen.append("Bildschirmmodus nicht auf 1920 × 1080 gestellt (macos_desktop.py entfällt)")
        befehl = ohne_desktop.replace("$RUNNER_TEMP/tk91-", "$GLIDE_MQ_RUNTIME/tk91-")
        plan.append({"name": name, "run": ersetze(name, befehl), "minuten": schritt["minuten"],
                     "env": {k: ersetze(name, v) for k, v in schritt["env"].items()}})
    if not python311:
        abweichungen.append("Python 3.11 nicht vorhanden, Einstellungen nur mit Python 3.14 geprüft")
        for schritt in plan:
            schritt["run"] = schritt["run"].replace('for py in "$PYTHON_311" "$MAC_PYTHON"; do', 'for py in "$MAC_PYTHON"; do')
            if "PYTHON_311" in schritt["run"]:
                raise Bedienfehler(f"„{schritt['name']}“ braucht Python 3.11")
    return plan, list(dict.fromkeys(abweichungen))


def sha256(pfad: Path) -> str:
    summe = hashlib.sha256()
    with pfad.open("rb") as datei:
        for teil in iter(lambda: datei.read(1 << 20), b""):
            summe.update(teil)
    return summe.hexdigest()


def ausgabe(*befehl, cwd=None) -> str:
    return subprocess.run([str(teil) for teil in befehl], cwd=cwd, check=True, text=True, capture_output=True).stdout.strip()


def pruefe_ziel(ziel: Path) -> None:
    aufgeloest = ziel.resolve()
    if ziel.exists():
        raise Bedienfehler(f"Zielordner besteht bereits: {ziel}")
    if any("onedrive" in teil.lower() for teil in aufgeloest.parts):
        raise Bedienfehler("Zielordner darf nicht in OneDrive liegen")
    if any((eltern / ".git").exists() for eltern in aufgeloest.parents):
        raise Bedienfehler("Zielordner darf nicht in einer Arbeitskopie liegen")


def hole_quellen(klon: Path, python: str, ziel: Path) -> None:
    pins = json.loads(ausgabe(python, "-B", "-c", (
        "import sys,platform,json; sys.path.insert(0,'packaging/runtime'); "
        "from runtime_contract import PINS,PYTHON_PINS; "
        "print(json.dumps(dict(PINS,python=PYTHON_PINS[platform.python_version()])))"), cwd=klon / GLIDE))
    for name, quelle in QUELLEN.items():
        ordner = ziel / name
        ordner.mkdir(parents=True)
        ausgabe("git", "init", "-q", cwd=ordner)
        ausgabe("git", "fetch", "-q", "--depth=1", quelle, pins[name], cwd=ordner)
        ausgabe("git", "checkout", "-q", "--detach", "FETCH_HEAD", cwd=ordner)


def fuehre_aus(plan: list[dict], umgebung: dict, cwd: Path, protokolle: Path) -> list[dict]:
    """Führt die Schritte nacheinander wie GitHub aus und hält beim ersten Fehler an."""
    protokolle.mkdir(parents=True, exist_ok=True)
    env_datei = Path(umgebung["GITHUB_ENV"])
    ergebnisse = []
    for nummer, schritt in enumerate(plan, 1):
        env_datei.write_text("", encoding="utf-8")
        protokoll = protokolle / f"{nummer:02d}.log"
        print(f"[{nummer}/{len(plan)}] {schritt['name']}", flush=True)
        beginn = time.monotonic()
        with protokoll.open("wb") as datei:
            prozess = subprocess.Popen(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", schritt["run"]],
                                       cwd=cwd, env={**umgebung, **schritt["env"]}, stdin=subprocess.DEVNULL,
                                       stdout=datei, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                code = prozess.wait(timeout=schritt["minuten"] * 60 or None)
            except BaseException as fehler:
                os.killpg(prozess.pid, 9)  # nur die eigene Prozessgruppe dieses Schritts
                prozess.wait()
                if not isinstance(fehler, subprocess.TimeoutExpired):
                    raise
                code = 124
        ergebnisse.append({"name": schritt["name"], "exitcode": code, "sekunden": round(time.monotonic() - beginn, 1),
                           "protokoll": protokoll.name})
        print(f"    Exitcode {code}, {ergebnisse[-1]['sekunden']} s", flush=True)
        if code:
            break
        for zeile in env_datei.read_text(encoding="utf-8").splitlines():
            name, _, wert = zeile.partition("=")
            umgebung[name] = wert
    return ergebnisse


def eingaben_abdruck(klon: Path, commit: str) -> str | None:
    skript = klon / ".github/scripts/pruefeingaben.py"
    if not skript.is_file():
        return None
    return ausgabe(sys.executable, "-B", "-c", (
        "import sys; sys.path.insert(0, sys.argv[1]); import pruefeingaben as p; "
        "print(p.fingerabdruck('paket-macos', p.git_tree(sys.argv[2])))"), skript.parent, commit, cwd=klon)


def melde(nachweis: dict, repo: str) -> None:
    dauer = round(sum(s["sekunden"] for s in nachweis["schritte"]) / 60)
    ausgabe("gh", "api", f"repos/{repo}/statuses/{nachweis['commit']}", "-f", f"context={STATUS}",
            "-f", f"state={'success' if nachweis['gruen'] else 'failure'}",
            "-f", f"description=Stufe {nachweis['stufe']}, macOS {nachweis['system']['macos']}, {dauer} min, kein Ersatz für Main")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--stufe", choices=STUFEN, default="paket")
    parser.add_argument("--commit", default="HEAD")
    parser.add_argument("--repo", type=Path, help="Arbeitskopie; Vorgabe: die dieses Werkzeugs")
    parser.add_argument("--ziel", type=Path, help="neuer Ordner; Vorgabe: ~/gq/mq-<commit>-<zeit>")
    parser.add_argument("--runtime", type=Path, help="Ordner mit vorhandenen " + ", ".join(RUNTIME_ORDNER))
    parser.add_argument("--python311", default=shutil.which("python3.11") or "")
    parser.add_argument("--plan", action="store_true", help="nur die Schritte zeigen, nichts ausführen")
    parser.add_argument("--melden", action="store_true", help=f"Commit-Status „{STATUS}“ setzen")
    args = parser.parse_args(argv)
    try:
        return ablauf(args)
    except Bedienfehler as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as fehler:
        print(f"Fehler: {fehler.cmd[0]} endete mit {fehler.returncode}: {(fehler.stderr or '').strip()}", file=sys.stderr)
        return 2


def ablauf(args) -> int:
    start = args.repo or Path(__file__).resolve().parent
    wurzel = Path(ausgabe("git", "rev-parse", "--show-toplevel", cwd=start))
    commit = ausgabe("git", "rev-parse", "--verify", f"{args.commit}^{{commit}}", cwd=wurzel)
    umgebung_workflow, schritte = lies_workflow(ausgabe("git", "show", f"{commit}:{WORKFLOW}", cwd=wurzel))
    plan, abweichungen = plane(schritte, args.stufe, args.runtime is not None, args.python311)
    if args.plan:
        print(f"Commit {commit}, Stufe {args.stufe}")
        for nummer, schritt in enumerate(plan, 1):
            print(f"{nummer}. {schritt['name']}")
        for text in abweichungen:
            print(f"Abweichung: {text}")
        return 0

    if (platform.system(), platform.machine()) != ("Darwin", "arm64"):
        raise Bedienfehler("Nur auf einem Mac mit Apple-Chip ausführbar (sonst --plan)")
    python = umgebung_workflow["MAC_PYTHON"]
    pin = re.search(r"/python/(\d+\.\d+\.\d+)/", umgebung_workflow["MAC_PYTHON_PKG_URL"])[1]
    if not Path(python).is_file() or ausgabe(python, "-c", "import platform; print(platform.python_version())") != pin:
        raise Bedienfehler(f"Benötigt Python {pin} von python.org unter {python}")
    if args.runtime:
        fehlend = [name for name in RUNTIME_ORDNER if not (args.runtime / name).is_dir()]
        if fehlend:
            raise Bedienfehler(f"In {args.runtime} fehlen: {', '.join(fehlend)}")
    remote = ausgabe("git", "remote", "get-url", "origin", cwd=wurzel)
    auf_github = bool(ausgabe("git", "branch", "-r", "--contains", commit, cwd=wurzel))
    if args.melden and not auf_github:
        raise Bedienfehler("Commit liegt nicht auf GitHub, --melden ist nicht möglich")

    zeit = _dt.datetime.now().astimezone()
    ziel = (args.ziel or Path.home() / "gq" / f"mq-{commit[:8]}-{zeit:%m%d-%H%M%S}").expanduser().absolute()
    pruefe_ziel(ziel)
    ziel.mkdir(parents=True)
    klon, temp, daten = ziel / "r", ziel / "t", ziel / "d"
    ausgabe("git", "clone", "-q", "--no-hardlinks", "--no-checkout", wurzel, klon)
    ausgabe("git", "checkout", "-q", "--detach", commit, cwd=klon)
    temp.mkdir()
    daten.mkdir()
    runtime = args.runtime.expanduser().resolve() if args.runtime else temp
    if not args.runtime:
        print("Tcl/Tk- und Python-Quellen werden geholt", flush=True)
        hole_quellen(klon, python, temp / "tk91-quellen")

    umgebung = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "GLIDE_", "GITHUB_", "GH_"))}
    umgebung.update(umgebung_workflow, RUNNER_TEMP=str(temp), GITHUB_ENV=str(temp / "github-env"), GITHUB_SHA=commit,
                    GLIDE_MQ_RUNTIME=str(runtime), GLIDE_DATA_DIR=str(daten))
    ergebnisse = fuehre_aus(plan, umgebung, klon / GLIDE, ziel / "protokolle")
    sauber = not ausgabe("git", "status", "--porcelain", cwd=klon)
    gruen = len(ergebnisse) == len(plan) and all(s["exitcode"] == 0 for s in ergebnisse) and sauber
    macos = platform.mac_ver()[0]
    runner = re.search(r"^    runs-on: (\S+)", ausgabe("git", "show", f"{commit}:{WORKFLOW}", cwd=wurzel), re.M)[1]
    bau = runtime / "tk91-runtime/runtime-bau.json"
    nachweis = {
        "format": 1, "gruen": gruen, "stufe": args.stufe, "zeit": zeit.isoformat(timespec="seconds"),
        "commit": commit, "tree": ausgabe("git", "rev-parse", f"{commit}^{{tree}}", cwd=klon),
        "auf_github": auf_github, "klon_nach_lauf_sauber": sauber, "mac_eingaben": eingaben_abdruck(klon, commit),
        "system": {"macos": macos, "architektur": platform.machine(), "python": pin},
        "runtime_bau_sha256": sha256(bau) if bau.is_file() else None,
        "schritte": ergebnisse, "schritte_geplant": len(plan),
        "pakete_sha256": {p.name: sha256(p) for p in sorted((temp / "glide-macos-bau").glob("Glide-*"))
                          if p.name.endswith((".tar.gz", ".dmg"))},
        "abweichungen": [f"macOS {macos} statt GitHub-Runner {runner}, keine frische Maschine",
                         "GLIDE_DATA_DIR zeigt in allen Schritten auf einen leeren Ordner"] + abweichungen,
    }
    (ziel / "nachweis.json").write_text(json.dumps(nachweis, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{'GRÜN' if gruen else 'ROT'}: {ziel / 'nachweis.json'}")
    if args.melden:
        treffer = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", remote)
        if not treffer:
            raise Bedienfehler("origin ist kein GitHub-Repository")
        melde(nachweis, treffer[1])
    return 0 if gruen else 1


if __name__ == "__main__":
    sys.exit(main())
