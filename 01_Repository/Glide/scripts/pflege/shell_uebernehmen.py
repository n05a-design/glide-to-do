# SPDX-License-Identifier: MPL-2.0
"""Übernimmt das Paket `glide_shell` in ein Folgeprojekt und prüft bestehende Kopien (D95).

Aufruf (Ziel ist der Quellordner des Folgeprojekts, in dem `glide_shell/` liegen soll):

    python3 -B scripts/pflege/shell_uebernehmen.py <Ziel>                   # anlegen oder aktualisieren
    python3 -B scripts/pflege/shell_uebernehmen.py --commit <Rev> <Ziel>    # reproduzierbar aus einem Commit
    python3 -B scripts/pflege/shell_uebernehmen.py --pruefen <Ziel>         # nur prüfen, nichts schreiben
    python3 -B scripts/pflege/shell_uebernehmen.py --ersetzen <Ziel>        # lokale Änderungen überschreiben
    python3 -B scripts/pflege/shell_uebernehmen.py --mit-bento <Ziel>      # zusätzlich glide_bento (seit Shell 0.7.0)

Das Werkzeug kopiert alle `*.py` und `*.md` aus `src/glide/glide_shell` sowie
den vollständigen Lizenztext `LICENSE` (MPL-2.0) aus der Repository-Wurzel nach
`<Ziel>/glide_shell` und schreibt daneben `SHELL_MANIFEST.json` mit
`SHELL_VERSION`, Glide-Systemversion, Quell-Commit, ob die Quelle diesem Commit
entspricht (`quelle_unveraendert`), Lizenz und SHA-256 jeder Datei.

Quelle:

- Ohne `--commit` dient die Arbeitskopie als Quelle. Ist sie im Shell-Ordner
  oder beim Lizenztext lokal verändert (auch unversionierte Dateien), verweigert
  das Werkzeug die Übernahme mit Exitcode 3; `--unsauber-erlauben` übernimmt
  bewusst und vermerkt `quelle_unveraendert: false`.
- Mit `--commit <Rev>` liest das Werkzeug genau die versionierten Dateien dieses
  Commits aus Git, unabhängig von der Arbeitskopie (reproduzierbare Übernahme).

Ziel:

- Stimmt die Kopie mit ihrem eigenen, gültigen Manifest überein, wird sie
  ersetzt. Dateien, die das alte Manifest nennt und die es in der Quelle nicht
  mehr gibt, werden entfernt; Dateien ohne Manifesteintrag bleiben stehen.
  Liefert die Shell neu eine Datei, die es in der Kopie schon ohne
  Manifesteintrag und mit anderem Inhalt gibt, bricht das Werkzeug ab.
- Weicht eine Datei von ihrem Manifest ab, ist das Manifest ungültig oder fehlt
  es bei einem nicht leeren Ordner, bricht das Werkzeug ab; `--ersetzen`
  überschreibt dann bewusst.

`--pruefen` meldet je Datei `aktuell`, `veraltet` (unverändert, aber älter
als die Quelle), `verändert` (abweichend vom eigenen Manifest), `fehlt`,
`neu in der Quelle`, `nicht mehr in der Quelle` oder `zusätzlich` (ein Modul
ohne Manifesteintrag, das als `glide_shell.<name>` importierbar wäre) sowie
Verstöße gegen das Manifestschema; Exitcode 0 nur, wenn alles aktuell ist.
Ohne Glide-Checkout prüft das Folgeprojekt seine Kopie mit
`python -m glide_shell.selftest` (Prüfung `manifest`).

Exitcodes: 0 in Ordnung, 1 Prüfung mit Abweichung, 2 Übernahme verweigert
(Konflikt im Ziel), 3 Quelle unbrauchbar (fehlt, beschädigt, lokal verändert
ohne Zustimmung oder Commit unbekannt).
"""
import argparse
import ast
import hashlib
import json
import os
import pathlib
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import urllib.parse

REPO = pathlib.Path(__file__).resolve().parents[2]
QUELLE = REPO / "src" / "glide" / "glide_shell"
LIZENZ = REPO.parents[1] / "LICENSE"
# E02: Liegt das Werkzeug als `tools/shell_uebernehmen.py` in einem Framework-Checkpoint
# (`CHECKPOINT.json` daneben), ist der eingefrorene Checkpoint die Quelle – nicht ein
# sich ändernder Glide-Arbeitsbaum. Vor jeder Nutzung werden alle Dateien gegen das
# Checkpoint-Manifest geprüft.
CHECKPOINT = pathlib.Path(__file__).resolve().parent.parent
CHECKPOINT_MODUS = (CHECKPOINT / "CHECKPOINT.json").is_file() and (CHECKPOINT / "src" / "glide_shell").is_dir()
if CHECKPOINT_MODUS:
    QUELLE = CHECKPOINT / "src" / "glide_shell"
    LIZENZ = QUELLE / "LICENSE"
PAKET = "glide_shell"
MANIFEST = "SHELL_MANIFEST.json"
LIZENZDATEI = "LICENSE"
# Quelltext, Anleitungen und freigegebene Markenressourcen; dazu der Lizenztext.
ANTEILE = (".py", ".md", ".json")  # .json seit 0.11.0: ECOSYSTEM_CATALOG.json (Manifeste liegen nur in Kopien)
ASSET_ORDNER = "brand_assets"  # seit 0.12.0: freigegebene Produktlogos des gemeinsamen Softwarekatalogs
ASSET_ANTEILE = (".svg", ".png")
SEMVER = re.compile(r"\d+\.\d+\.\d+")
HEX64 = re.compile(r"[0-9a-f]{64}")
MANIFEST_NAMEN = ("SHELL_MANIFEST.json", "BENTO_MANIFEST.json", "CHECKPOINT.json", "SICHERUNG.json")
HEX40 = re.compile(r"[0-9a-f]{40}")
OK, ABWEICHUNG, VERWEIGERT, QUELLFEHLER = 0, 1, 2, 3


def _gueltiger_dateiname(name):
    """True für flache Shell-Dateien oder explizit freigegebene `brand_assets/<datei>`."""
    if not isinstance(name, str) or not name or "\\" in name or ".." in name:
        return False
    teile = name.split("/")
    if len(teile) == 1:
        teil = teile[0]
        return teil not in ("", ".", "..", MANIFEST) and not teil.startswith(".") and os.path.basename(teil) == teil
    if len(teile) == 2 and teile[0] == ASSET_ORDNER:
        teil = teile[1]
        return bool(teil) and not teil.startswith(".") and teil not in (".", "..") and os.path.basename(teil) == teil
    return False


class QuellFehler(Exception):
    """Die Quelle ist nicht nutzbar (Exitcode 3)."""


def sha(pfad):
    return hashlib.sha256(pfad.read_bytes()).hexdigest()


def sha_bytes(inhalt):
    return hashlib.sha256(inhalt).hexdigest()


def version_aus_text(text):
    """SHELL_VERSION aus dem Quelltext von `__init__.py`; None, wenn sie fehlt oder kein SemVer ist."""
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return None
    for knoten in baum.body:
        if (isinstance(knoten, ast.Assign) and isinstance(knoten.value, ast.Constant)
                and any(getattr(z, "id", None) == "SHELL_VERSION" for z in knoten.targets)):
            wert = knoten.value.value
            return wert if isinstance(wert, str) and SEMVER.fullmatch(wert) else None
    return None


def shell_version(ordner=QUELLE):
    pfad = ordner / "__init__.py"
    wert = version_aus_text(pfad.read_text(encoding="utf-8")) if pfad.is_file() else None
    if wert is None:
        raise QuellFehler(f"{pfad}: SHELL_VERSION fehlt oder ist kein SemVer")
    return wert


def _git(*argumente, text=True):
    try:
        return subprocess.run(["git", "-C", str(REPO), *argumente], capture_output=True, text=text, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None


def _checkpoint_daten():
    """CHECKPOINT.json nach Prüfung aller Dateien; QuellFehler bei Abweichung."""
    daten = json.loads((CHECKPOINT / "CHECKPOINT.json").read_text(encoding="utf-8"))
    for eintrag in daten.get("files") or []:
        datei = CHECKPOINT / eintrag["path"]
        if not datei.is_file() or sha(datei) != eintrag["sha256"]:
            raise QuellFehler(f"Checkpoint {str(daten.get('snapshot_id'))[:16]}: {eintrag['path']} fehlt oder ist verändert")
    return daten


def quell_commit():
    if CHECKPOINT_MODUS:
        return _checkpoint_daten().get("source_commit")
    lauf = _git("rev-parse", "HEAD")
    return (lauf.stdout.strip() or None) if lauf and lauf.returncode == 0 else None


def quelle_unveraendert():
    """True, wenn `glide_shell` und der Lizenztext dem Quell-Commit entsprechen; None ohne Git."""
    if CHECKPOINT_MODUS:
        return not _checkpoint_daten().get("source_has_local_changes", True)
    lauf = _git("status", "--porcelain", "--untracked-files=all", "--", str(QUELLE), str(LIZENZ))
    return not lauf.stdout.strip() if lauf and lauf.returncode == 0 else None


def _quelle_arbeitskopie(unsauber_erlauben):
    if not (QUELLE / "__init__.py").is_file():
        raise QuellFehler(f"{QUELLE}: Shell-Quelle fehlt")
    if not LIZENZ.is_file():
        raise QuellFehler(f"{LIZENZ}: Lizenztext fehlt")
    unveraendert = quelle_unveraendert()
    if unveraendert is False and not unsauber_erlauben:
        raise QuellFehler(f"{QUELLE}: lokal verändert gegenüber dem Commit – committen, mit --commit "
                          "aus einem Commit übernehmen oder mit --unsauber-erlauben bewusst übernehmen")
    dateien = {p.name: p.read_bytes() for p in sorted(QUELLE.iterdir())
               if p.is_file() and p.suffix in ANTEILE and p.name not in MANIFEST_NAMEN}
    asset_dir = QUELLE / ASSET_ORDNER
    if asset_dir.is_dir() and not asset_dir.is_symlink():
        for p in sorted(asset_dir.iterdir()):
            if p.is_file() and not p.is_symlink() and p.suffix.casefold() in ASSET_ANTEILE:
                dateien[f"{ASSET_ORDNER}/{p.name}"] = p.read_bytes()
    dateien[LIZENZDATEI] = LIZENZ.read_bytes()
    if CHECKPOINT_MODUS:
        daten = _checkpoint_daten()
        return {"dateien": dateien, "commit": daten.get("source_commit"), "unveraendert": unveraendert,
                "system": daten.get("glide_system_version"), "snapshot": daten.get("snapshot_id")}
    system = REPO / "GLIDE_SYSTEM_VERSION"
    return {"dateien": dateien, "commit": quell_commit(), "unveraendert": unveraendert,
            "system": system.read_text(encoding="utf-8").strip() if system.is_file() else None}


def _git_datei(commit, pfad):
    lauf = _git("show", f"{commit}:{pfad}", text=False)
    if not lauf or lauf.returncode != 0:
        raise QuellFehler(f"{commit[:12]}:{pfad} fehlt im Commit")
    return lauf.stdout


def _quelle_commit(rev):
    lauf = _git("rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}")
    if not lauf or lauf.returncode != 0 or not lauf.stdout.strip():
        raise QuellFehler(f"{rev}: Commit unbekannt")
    commit = lauf.stdout.strip()
    praefix = _git("rev-parse", "--show-prefix").stdout.strip()
    ordner = f"{praefix}src/glide/glide_shell/"
    liste = _git("ls-tree", "-r", "--full-tree", "--name-only", commit, ordner)
    namen = []
    if liste and liste.returncode == 0:
        for z in liste.stdout.splitlines():
            if not z.startswith(ordner):
                continue
            rel = pathlib.PurePosixPath(z[len(ordner):])
            if len(rel.parts) == 1 and rel.suffix in ANTEILE and rel.name not in MANIFEST_NAMEN:
                namen.append(rel.as_posix())
            elif len(rel.parts) == 2 and rel.parts[0] == ASSET_ORDNER and rel.suffix.casefold() in ASSET_ANTEILE:
                namen.append(rel.as_posix())
    namen = sorted(namen)
    if "__init__.py" not in namen:
        raise QuellFehler(f"{commit[:12]}: Shell-Quelle fehlt im Commit")
    dateien = {n: _git_datei(commit, ordner + n) for n in namen}
    dateien[LIZENZDATEI] = _git_datei(commit, LIZENZDATEI)
    system = _git_datei(commit, f"{praefix}GLIDE_SYSTEM_VERSION").decode("utf-8").strip()
    return {"dateien": dateien, "commit": commit, "unveraendert": True, "system": system}


def quelle_lesen(commit=None, unsauber_erlauben=False):
    """Liefert die zu übernehmende Quelle; QuellFehler, wenn sie fehlt, beschädigt oder unsauber ist."""
    if commit and CHECKPOINT_MODUS:
        raise QuellFehler("--commit ist im Checkpoint nicht verfügbar; der Checkpoint ist die Quelle")
    quelle = _quelle_commit(commit) if commit else _quelle_arbeitskopie(unsauber_erlauben)
    try:
        version = version_aus_text(quelle["dateien"]["__init__.py"].decode("utf-8"))
    except UnicodeDecodeError:
        version = None
    if version is None:
        raise QuellFehler("__init__.py der Quelle: SHELL_VERSION fehlt oder ist kein SemVer")
    quelle["version"] = version
    quelle["hashes"] = {name: sha_bytes(inhalt) for name, inhalt in quelle["dateien"].items()}
    return quelle


def quelldateien():
    """SHA-256 der Shell-Dateien der Arbeitskopie (ohne Sauberkeitsprüfung)."""
    return quelle_lesen(unsauber_erlauben=True)["hashes"]


def manifest_fehler(daten, ordner=None):
    """Verstöße gegen das Manifestschema; leer, wenn das Manifest gültig und in sich stimmig ist."""
    if not isinstance(daten, dict):
        return ["kein JSON-Objekt"]
    fehler = []
    dateien = daten.get("dateien")
    if daten.get("paket") != PAKET:
        fehler.append(f"paket ist nicht {PAKET}")
    if daten.get("lizenz") != "MPL-2.0":
        fehler.append("lizenz ist nicht MPL-2.0")
    if not (isinstance(daten.get("shell_version"), str) and SEMVER.fullmatch(daten["shell_version"])):
        fehler.append("shell_version fehlt oder ist kein SemVer")
    commit = daten.get("quell_commit")
    if commit is not None and not (isinstance(commit, str) and HEX40.fullmatch(commit)):
        fehler.append("quell_commit ist kein Commit-Hash")
    if not isinstance(dateien, dict) or "__init__.py" not in dateien:
        return fehler + ["dateien fehlt oder nennt kein __init__.py"]
    for name, wert in sorted(dateien.items()):
        if not _gueltiger_dateiname(name):
            fehler.append(f"unzulässiger Dateiname {name!r}")
        elif not (isinstance(wert, str) and HEX64.fullmatch(wert)):
            fehler.append(f"{name}: kein SHA-256")
        elif ordner is not None and (ordner / pathlib.PurePosixPath(name)).is_symlink():
            fehler.append(f"{name}: symbolischer Link ist unzulässig")
    if ordner is not None and (ordner / MANIFEST).is_symlink():
        fehler.append(f"{MANIFEST}: symbolischer Link ist unzulässig")
    if ordner is not None and not fehler and (ordner / "__init__.py").is_file():
        version = version_aus_text((ordner / "__init__.py").read_text(encoding="utf-8", errors="replace"))
        if version != daten["shell_version"]:
            fehler.append(f"shell_version {daten['shell_version']} widerspricht __init__.py ({version})")
    return fehler


def manifest_lesen(ordner):
    """(Manifest, Fehlerliste); (None, []) ohne Manifest."""
    pfad = ordner / MANIFEST
    if not pfad.is_file():
        return None, []
    if pfad.is_symlink():
        return {}, [f"{MANIFEST}: symbolischer Link ist unzulässig"]
    try:
        daten = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}, ["nicht lesbar"]
    return daten, manifest_fehler(daten, ordner)


def schreiben_atomar(ziel, inhalt):
    ziel.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=ziel.parent, prefix="." + ziel.name + ".")
    try:
        with os.fdopen(fd, "wb") as datei:
            datei.write(inhalt)
        os.replace(temp, ziel)
    except BaseException:
        pathlib.Path(temp).unlink(missing_ok=True)
        raise


def lokale_abweichungen(ordner, manifest):
    """Dateien der Kopie, die nicht mehr ihrem eigenen Manifest entsprechen."""
    if not isinstance(manifest, dict) or not isinstance(manifest.get("dateien"), dict):
        return []
    abweichend = []
    for name, wert in sorted(manifest["dateien"].items()):
        pfad = ordner / name
        if pfad.is_symlink():
            abweichend.append((name, "symbolischer Link"))
        elif not pfad.is_file():
            abweichend.append((name, "fehlt"))
        elif sha(pfad) != wert:
            abweichend.append((name, "verändert"))
    return abweichend


def fremde_kollisionen(ordner, manifest, quelle):
    """Eigene Dateien ohne Manifesteintrag, die eine neue Shell-Datei gleichen Namens überschreiben würde."""
    return [name for name in sorted(quelle) if name not in manifest["dateien"]
            and (ordner / name).is_file() and sha(ordner / name) != quelle[name]]


def zusaetzliche_module(ordner, bekannt):
    """Module im Paketordner ohne Eintrag, die als `glide_shell.<name>` importierbar wären."""
    return sorted(p.name for p in ordner.iterdir()
                  if p.name not in bekannt and (p.suffix == ".py" or (p.is_dir() and (p / "__init__.py").is_file())))


def pruefen(ordner, quelle=None):
    """(Manifest, Zeilen) der Kopie gegenüber der Quelle; Manifestfehler stehen als Zeilen `SHELL_MANIFEST.json`."""
    quelle = quelle if quelle is not None else quelldateien()
    manifest, fehler = manifest_lesen(ordner)
    eigen = manifest["dateien"] if manifest and not fehler else {}
    zeilen = []
    if manifest is None:
        zeilen.append((MANIFEST, "fehlt"))
    else:
        zeilen.extend((MANIFEST, f"ungültig: {f}") for f in fehler)
    for name in sorted(set(quelle) | set(eigen)):
        pfad = ordner / name
        if pfad.is_symlink():
            zeilen.append((name, "symbolischer Link (unzulässig)"))
        elif name not in quelle:
            zeilen.append((name, "nicht mehr in der Quelle"))
        elif not pfad.is_file():
            zeilen.append((name, "fehlt" if name in eigen else "neu in der Quelle"))
        elif name in eigen:
            if sha(pfad) != eigen[name]:
                zeilen.append((name, "verändert"))
            elif sha(pfad) == quelle[name]:
                zeilen.append((name, "aktuell"))
            else:
                zeilen.append((name, "veraltet"))
        elif manifest is not None and not fehler:
            zeilen.append((name, "ohne Manifesteintrag"))
        elif sha(pfad) == quelle[name]:
            zeilen.append((name, "aktuell"))
        else:
            zeilen.append((name, "verändert"))
    zeilen.extend((name, "zusätzlich, ohne Manifesteintrag als Modul importierbar")
                  for name in zusaetzliche_module(ordner, set(quelle) | set(eigen) | {"__pycache__"}))
    return (manifest if not fehler else None), zeilen


def _semver(text):
    return tuple(int(teil) for teil in text.split("."))


def _verweigern(ordner, manifest, fehler, quelle, quelle_version=None):
    """Gründe, die Übernahme ohne `--ersetzen` abzulehnen; leer, wenn sie gefahrlos ist."""
    vorhanden = [p.name for p in ordner.iterdir() if p.name not in (MANIFEST, "__pycache__")]
    hinweis = " – mit --ersetzen bewusst überschreiben"
    symlinks = [p.name for p in ordner.iterdir() if p.is_symlink()]
    if symlinks:
        return [f"{name}: symbolischer Link im Zielordner (unzulässig){hinweis}" for name in sorted(symlinks)]
    if manifest is None:
        return [f"{ordner}: Ordner ist nicht leer und hat kein {MANIFEST}{hinweis}"] if vorhanden else []
    if fehler:
        return [f"{MANIFEST}: ungültig ({f}){hinweis}" for f in fehler]
    gruende = []
    vorhanden_version = manifest.get("shell_version")
    if quelle_version and isinstance(vorhanden_version, str) and SEMVER.fullmatch(vorhanden_version) \
            and _semver(vorhanden_version) > _semver(quelle_version):
        gruende.append(f"{MANIFEST}: Kopie {vorhanden_version} ist neuer als die Quelle {quelle_version} "
                       f"(Herabstufung){hinweis}")
    gruende += [f"{name}: {art} gegenüber {MANIFEST}{hinweis}" for name, art in lokale_abweichungen(ordner, manifest)]
    gruende += [f"{name}: eigene Datei ohne Manifesteintrag, die Shell liefert jetzt dieselbe Datei{hinweis}"
                for name in fremde_kollisionen(ordner, manifest, quelle)]
    return gruende


PROJEKT_WURZEL_MARKER = (
    ".git",
    "pyproject.toml",
    "setup.py",
    "setup.cfg",
    "Pipfile",
    "requirements.txt",
    "AGENTS.md",
    "CLAUDE.md",
)


def ermittle_projekt_root(ordner, explizit=None):
    """Ermittelt die Projektwurzel für den Agenten-Bootstrap.

    Unterscheidet eindeutig zwischen:
    - Glide-Repository-Wurzel (wird als Ziel abgewiesen)
    - Consumer-Projektwurzel (wo AGENTS.md, .agents/, .claude/ platziert werden)
    - Shell-Zielverzeichnis (ordner, wo glide_shell/ liegt)
    """
    quelle = QUELLE.resolve()
    repo_src = (REPO / "src").resolve()

    if explizit is not None:
        root = pathlib.Path(explizit).expanduser().resolve()
        if root == quelle or quelle in root.parents or repo_src in root.parents or root == REPO.resolve():
            raise ValueError(f"Projektwurzel {root} darf nicht im Glide-Repository liegen")
        if root.exists() and not root.is_dir():
            raise ValueError(f"Projektwurzel {root} ist kein Verzeichnis")
        return root

    # Automatische Erkennung: Aufstieg von ordner.parent
    start = ordner.parent.resolve()
    kandidat = start
    while True:
        if kandidat == quelle or quelle in kandidat.parents or repo_src in kandidat.parents or kandidat == REPO.resolve():
            break
        for marker in PROJEKT_WURZEL_MARKER:
            if (kandidat / marker).exists():
                return kandidat
        if kandidat.parent == kandidat:
            break
        kandidat = kandidat.parent

    # Layout-Heuristik für Standard-Python-Strukturen (z. B. projekt/src/app/glide_shell)
    if start.parent.name == "src" and start.parent.parent != start.parent:
        return start.parent.parent
    if start.name == "src" and start.parent != start:
        return start.parent

    # Flache Struktur als Standard-Fallback: consumer/glide_shell -> consumer
    return start


def _rel_url(ziel_pfad, basis_ordner):
    """Berechnet einen relativen POSIX-Pfad für Markdown-Links mit RFC 3986-Codierung."""
    rel = os.path.relpath(ziel_pfad, basis_ordner).replace("\\", "/")
    return urllib.parse.quote(rel, safe="/@:")


def generiere_bootstrap_inhalte(projekt_root, shell_ordner):
    """Erzeugt dynamisch korrekte Inhalte für AGENTS.md und die Skills mit exakten relativen Pfaden."""
    anleitung_de = shell_ordner / "KI_ANLEITUNG_NEUE_PROJEKTE.md"
    anleitung_en = shell_ordner / "AI_GUIDE_NEW_PROJECTS.md"
    startprompt = shell_ordner / "STARTPROMPT_KI.md"
    design = shell_ordner / "DESIGN_RICHTLINIEN.md"
    manifest = shell_ordner / "SHELL_MANIFEST.json"

    link_de_root = _rel_url(anleitung_de, projekt_root)
    link_en_root = _rel_url(anleitung_en, projekt_root)
    link_prompt_root = _rel_url(startprompt, projekt_root)
    link_design_root = _rel_url(design, projekt_root)
    link_manifest_root = _rel_url(manifest, projekt_root)

    rel_shell_from_root = os.path.relpath(shell_ordner, projekt_root).replace("\\", "/")
    cmd_cd_posix = ""
    cmd_cd_ps = ""
    if rel_shell_from_root not in (".", "glide_shell"):
        parent_dir = rel_shell_from_root.rsplit("/", 1)[0]
        cmd_cd_posix = f"cd {shlex.quote(parent_dir)} && "
        ps_path = parent_dir.replace("'", "''")
        cmd_cd_ps = f"Set-Location -LiteralPath '{ps_path}' -ErrorAction Stop; "

    selftest_cmd_posix = f"{cmd_cd_posix}python3 -m glide_shell.selftest"
    selftest_cmd_ps = f"{cmd_cd_ps}python -m glide_shell.selftest"
    selftest_cmd = selftest_cmd_posix
    if cmd_cd_posix:
        selftest_doc = f"`{selftest_cmd_posix}` (Windows: `{selftest_cmd_ps}`)"
    else:
        selftest_doc = f"`python3 -m glide_shell.selftest` (Windows: `python -m glide_shell.selftest`)"

    inhalt_agents = (
        "# Einstieg für KI-Agenten (Folgeprojekt mit Glide Shell)\n\n"
        f"Dieses Projekt nutzt die **Glide Shell** (`{rel_shell_from_root}/`) als anwendungsneutrales Desktop- und Tk-Fundament.\n\n"
        "## Verbindliche Quellen für Agenten\n\n"
        f"1. **KI-Anleitung für neue Projekte:** [`{rel_shell_from_root}/KI_ANLEITUNG_NEUE_PROJEKTE.md`]({link_de_root}) "
        f"(Englisch: [`{rel_shell_from_root}/AI_GUIDE_NEW_PROJECTS.md`]({link_en_root}))\n"
        f"2. **Startprompt für KI-Sitzungen:** [`{rel_shell_from_root}/STARTPROMPT_KI.md`]({link_prompt_root})\n"
        f"3. **Portabler Designvertrag:** [`{rel_shell_from_root}/DESIGN_RICHTLINIEN.md`]({link_design_root})\n"
        f"4. **Shell-Manifest:** [`{rel_shell_from_root}/SHELL_MANIFEST.json`]({link_manifest_root})\n"
        f"5. **Selbsttest der Shell:** {selftest_doc}\n\n"
        "## Grundregeln\n\n"
        f"- **Keine Modifikation der Shell:** Die Dateien unter `{rel_shell_from_root}/` werden nicht manuell editiert; Updates erfolgen über `shell_uebernehmen.py`.\n"
        "- **Fachlogik im Host:** Fachlogik, Domänenmodelle und Fach-UI gehören in das Host-Projekt, nicht in die Shell.\n"
        "- **Designvertrag einhalten:** Universelle Gestaltungsregeln P1–P6, B15 (Knopfschutz), B11 (Hierarchie vor Metadaten), Fokus und Kontrast gelten für alle Oberflächen.\n"
    )

    skill_agents_dir = projekt_root / ".agents" / "skills" / "glide-shell"
    link_de_agents = _rel_url(anleitung_de, skill_agents_dir)
    link_prompt_agents = _rel_url(startprompt, skill_agents_dir)
    link_design_agents = _rel_url(design, skill_agents_dir)
    link_manifest_agents = _rel_url(manifest, skill_agents_dir)

    inhalt_skill_agents = (
        "---\n"
        "name: glide-shell\n"
        "description: Anleitung und Regeln für die Nutzung der Glide Shell in diesem Projekt. Verwenden bei UI-Entwicklung mit Tkinter, Dialogen, Tastaturkürzeln oder beim Aktualisieren der Shell.\n"
        "---\n\n"
        "# Glide Shell – Projektnutzung\n\n"
        "Dieses Projekt verwendet die **Glide Shell** als UI-Fundament.\n\n"
        "## Wichtige Referenzen\n\n"
        f"- Anleitung: [KI_ANLEITUNG_NEUE_PROJEKTE.md]({link_de_agents})\n"
        f"- Startprompt: [STARTPROMPT_KI.md]({link_prompt_agents})\n"
        f"- Portabler Designvertrag: [DESIGN_RICHTLINIEN.md]({link_design_agents})\n"
        f"- Manifest: [SHELL_MANIFEST.json]({link_manifest_agents})\n\n"
        "## Regeln\n\n"
        f"- Dateien in `{rel_shell_from_root}/` nicht manuell ändern.\n"
        f"- Vor und nach UI-Arbeiten: {selftest_doc}.\n"
        "- Designvertrag (P1–P6, B15, B11, Kontrast, Fokus) beachten.\n"
    )

    skill_claude_dir = projekt_root / ".claude" / "skills" / "glide-shell"
    link_de_claude = _rel_url(anleitung_de, skill_claude_dir)
    link_prompt_claude = _rel_url(startprompt, skill_claude_dir)
    link_design_claude = _rel_url(design, skill_claude_dir)
    link_manifest_claude = _rel_url(manifest, skill_claude_dir)

    inhalt_skill_claude = (
        "---\n"
        "name: glide-shell\n"
        "description: Anleitung und Regeln für die Nutzung der Glide Shell in diesem Projekt. Verwenden bei UI-Entwicklung mit Tkinter, Dialogen, Tastaturkürzeln oder beim Aktualisieren der Shell.\n"
        "---\n\n"
        "# Glide Shell – Projektnutzung\n\n"
        "Dieses Projekt verwendet die **Glide Shell** als UI-Fundament.\n\n"
        "## Wichtige Referenzen\n\n"
        f"- Anleitung: [KI_ANLEITUNG_NEUE_PROJEKTE.md]({link_de_claude})\n"
        f"- Startprompt: [STARTPROMPT_KI.md]({link_prompt_claude})\n"
        f"- Portabler Designvertrag: [DESIGN_RICHTLINIEN.md]({link_design_claude})\n"
        f"- Manifest: [SHELL_MANIFEST.json]({link_manifest_claude})\n\n"
        "## Regeln\n\n"
        f"- Dateien in `{rel_shell_from_root}/` nicht manuell ändern.\n"
        f"- Vor und nach UI-Arbeiten: {selftest_doc}.\n"
        "- Designvertrag (P1–P6, B15, B11, Kontrast, Fokus) beachten.\n"
    )

    return inhalt_agents, inhalt_skill_agents, inhalt_skill_claude


class BootstrapTransaction:
    """Verwaltet den transaktionssicheren Bootstrap mit Snapshot und Rollback."""

    def __init__(self, projekt_root, shell_ordner, ersetzen=False):
        self.projekt_root = pathlib.Path(projekt_root).resolve()
        self.shell_ordner = pathlib.Path(shell_ordner).resolve()
        self.ersetzen = ersetzen
        self.files_before = {}
        self.dirs_created = []

    def prepare(self):
        targets = [
            self.projekt_root / "AGENTS.md",
            self.projekt_root / ".agents" / "skills" / "glide-shell" / "SKILL.md",
            self.projekt_root / ".claude" / "skills" / "glide-shell" / "SKILL.md",
        ]
        for t in targets:
            try:
                t.parent.resolve().relative_to(self.projekt_root)
            except ValueError:
                raise ValueError(f"Sicherheitsfehler: Zielpfad {t} liegt außerhalb der Projektwurzel {self.projekt_root}")

            if t.is_symlink():
                link_ziel = (t.parent / os.readlink(t)).resolve()
                try:
                    link_ziel.relative_to(self.projekt_root)
                except ValueError:
                    raise ValueError(f"Sicherheitsfehler: Symlink {t.name} verweist auf externes Ziel außerhalb des Projekts ({link_ziel})")
                self.files_before[t] = ("symlink", os.readlink(t))
            elif t.is_dir():
                raise ValueError(f"{t}: Zielpfad ist ein Verzeichnis (Dateityp unzulässig)")
            elif t.is_file():
                self.files_before[t] = ("file", t.read_bytes())
            elif t.exists():
                raise ValueError(f"{t}: Zielpfad ist ein unzulässiger Dateisystemtyp")
            else:
                self.files_before[t] = ("absent", None)

    def execute(self):
        inhalt_agents, inhalt_agents_skill, inhalt_claude_skill = generiere_bootstrap_inhalte(
            self.projekt_root, self.shell_ordner
        )
        meldungen = []
        agents_md = self.projekt_root / "AGENTS.md"
        skill_agents = self.projekt_root / ".agents" / "skills" / "glide-shell" / "SKILL.md"
        skill_claude = self.projekt_root / ".claude" / "skills" / "glide-shell" / "SKILL.md"

        plan = [
            (agents_md, inhalt_agents, "Agenten-Einstiegspunkt"),
            (skill_agents, inhalt_agents_skill, "Antigravity/Codex-Skill"),
            (skill_claude, inhalt_claude_skill, "Claude-Skill"),
        ]

        for target_file, content, label in plan:
            file_type, old_data = self.files_before.get(target_file, ("absent", None))
            existed = (file_type != "absent")
            if existed and not self.ersetzen:
                meldungen.append(f"{target_file.relative_to(self.projekt_root)}: existiert bereits (unverändert beibehalten)")
                continue

            if target_file.is_symlink():
                target_file.unlink()

            cur = target_file.parent
            parents_to_create = []
            while cur != self.projekt_root and not cur.exists():
                parents_to_create.append(cur)
                cur = cur.parent
            for p in reversed(parents_to_create):
                p.mkdir(parents=True, exist_ok=True)
                if p not in self.dirs_created:
                    self.dirs_created.append(p)

            schreiben_atomar(target_file, content.encode("utf-8"))
            action = "aktualisiert" if existed else "angelegt"
            meldungen.append(f"{target_file.relative_to(self.projekt_root)}: {action} ({label})")

        return meldungen

    def rollback(self):
        """Führt Rollback aus und gibt eine Liste aller aufgetretenen Fehler zurück.

        Gibt eine leere Liste zurück, wenn der Rollback vollständig und verifiziert erfolgreich war.
        """
        errors = []
        for target_file, (file_type, old_data) in self.files_before.items():
            try:
                if file_type == "absent":
                    target_file.unlink(missing_ok=True)
                elif file_type == "file":
                    if target_file.is_symlink() or target_file.is_dir():
                        target_file.unlink(missing_ok=True)
                    schreiben_atomar(target_file, old_data)
                elif file_type == "symlink":
                    target_file.unlink(missing_ok=True)
                    target_file.symlink_to(old_data)
            except Exception as exc:
                errors.append(f"{target_file.name}: Wiederherstellung fehlgeschlagen ({exc})")

        for d in reversed(self.dirs_created):
            try:
                if d.exists() and not any(d.iterdir()):
                    d.rmdir()
            except Exception as exc:
                errors.append(f"{d.name}: Verzeichnisbereinigung fehlgeschlagen ({exc})")

        # Integritätsprüfung nach Rollback
        for target_file, (file_type, old_data) in self.files_before.items():
            try:
                if file_type == "absent":
                    if target_file.is_symlink() or target_file.exists():
                        errors.append(f"{target_file.name}: Datei sollte nach Rollback nicht existieren")
                elif file_type == "file":
                    if target_file.is_symlink():
                        errors.append(f"{target_file.name}: ist nach Rollback symbolischer Link statt Datei")
                    elif not target_file.is_file():
                        errors.append(f"{target_file.name}: fehlt nach Rollback")
                    elif target_file.read_bytes() != old_data:
                        errors.append(f"{target_file.name}: Dateiinhalt weicht nach Rollback ab")
                elif file_type == "symlink":
                    if not target_file.is_symlink():
                        errors.append(f"{target_file.name}: ist nach Rollback kein symbolischer Link")
                    elif os.readlink(target_file) != old_data:
                        errors.append(f"{target_file.name}: Symlink-Ziel weicht nach Rollback ab")
            except Exception as exc:
                errors.append(f"{target_file.name}: Integritätsprüfung nach Rollback fehlgeschlagen ({exc})")

        return errors


def pruefe_bootstrap(projekt_root, shell_ordner):
    """Prüft den Agenten-Bootstrap inhaltlich und strukturell.

    Gibt ein Dict zurück: {rel_name: (status, detail_meldung)}

    Statuswerte:
    - korrekt verwaltet: Entspricht exakt dem aktuellen generierten Standard
    - gültig angepasst: Eigene Datei, aber mit gültigem YAML-Frontmatter (bei Skills)
                        und funktionierenden relativen Links zur Shell
    - veraltet: Datei existiert, aber verweist auf tote Pfade oder alte Shell-Strukturen
    - beschädigt: Dateisystemfehler, ungültiges YAML-Frontmatter oder beschädigte Syntax
    - nicht vorhanden: Datei fehlt
    - nicht überprüfbar: Lesefehler / Berechtigungsproblem
    """
    projekt_root = pathlib.Path(projekt_root).resolve()
    shell_ordner = pathlib.Path(shell_ordner).resolve()

    standard_agents, standard_skill_agents, standard_skill_claude = generiere_bootstrap_inhalte(
        projekt_root, shell_ordner
    )

    ziele = [
        (projekt_root / "AGENTS.md", standard_agents, "AGENTS.md", False),
        (projekt_root / ".agents" / "skills" / "glide-shell" / "SKILL.md", standard_skill_agents, ".agents/skills/glide-shell/SKILL.md", True),
        (projekt_root / ".claude" / "skills" / "glide-shell" / "SKILL.md", standard_skill_claude, ".claude/skills/glide-shell/SKILL.md", True),
    ]

    ergebnisse = {}

    for pfad, standard_inhalt, rel_name, is_skill in ziele:
        if pfad.is_symlink():
            ergebnisse[rel_name] = ("beschädigt", "symbolischer Link ist unzulässig")
            continue
        if pfad.is_dir():
            ergebnisse[rel_name] = ("beschädigt", "ist ein Verzeichnis statt regulärer Datei")
            continue
        if not pfad.exists():
            ergebnisse[rel_name] = ("nicht vorhanden", "Datei fehlt")
            continue

        try:
            inhalt = pfad.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            ergebnisse[rel_name] = ("beschädigt", "kein gültiges UTF-8")
            continue
        except OSError as exc:
            ergebnisse[rel_name] = ("nicht überprüfbar", f"Lesefehler ({exc})")
            continue

        if inhalt == standard_inhalt:
            ergebnisse[rel_name] = ("korrekt verwaltet", "entspricht dem aktuellen Standard")
            continue

        fehlliste = []

        if is_skill:
            if not inhalt.startswith("---\n"):
                fehlliste.append("fehlendes YAML-Frontmatter (muss mit '---' beginnen)")
            else:
                ende = inhalt.find("\n---\n", 4)
                if ende == -1:
                    fehlliste.append("unvollständiges YAML-Frontmatter (schließendes '---' fehlt)")
                else:
                    fm = inhalt[4:ende]
                    if "name:" not in fm or "description:" not in fm:
                        fehlliste.append("YAML-Frontmatter muss 'name' und 'description' enthalten")

        link_muster = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
        links = link_muster.findall(inhalt)
        tote_links = []
        for text, url in links:
            url_clean = url.strip()
            if url_clean.startswith(("http://", "https://", "mailto:", "#")):
                continue
            ziel_rel = urllib.parse.unquote(url_clean.split("#")[0])
            if not ziel_rel:
                continue
            ziel_datei = (pfad.parent / ziel_rel).resolve()
            if not ziel_datei.exists():
                tote_links.append(f"{ziel_rel}")

        if tote_links:
            fehlliste.append(f"tote Dokumentverweise: {', '.join(tote_links[:3])}")

        if "glide_shell" not in inhalt:
            fehlliste.append("keine Referenz auf glide_shell enthalten")

        if fehlliste:
            if any("tote Dokumentverweise" in f for f in fehlliste):
                ergebnisse[rel_name] = ("veraltet", "; ".join(fehlliste))
            else:
                ergebnisse[rel_name] = ("beschädigt", "; ".join(fehlliste))
        else:
            ergebnisse[rel_name] = ("gültig angepasst", "benutzerdefinierte Inhalte mit gültigen Verweisen und Frontmatter")

    return ergebnisse


def bootstrap_agenten(projekt_ordner, shell_ordner=None, ersetzen=False):
    """Kompatibilitäts-Funktion für Agenten-Bootstrap mit atomarem Rollback bei Fehlern."""
    p_root = pathlib.Path(projekt_ordner).resolve()
    s_ordner = pathlib.Path(shell_ordner).resolve() if shell_ordner else (p_root / PAKET)
    tx = BootstrapTransaction(p_root, s_ordner, ersetzen=ersetzen)
    tx.prepare()
    try:
        return tx.execute()
    except BaseException as exc:
        rollback_errors = tx.rollback()
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise
        if rollback_errors:
            raise RuntimeError(
                f"Agenten-Bootstrap fehlgeschlagen ({exc}) und Rollback unvollständig: {'; '.join(rollback_errors)}"
            ) from exc
        raise RuntimeError(
            f"Agenten-Bootstrap fehlgeschlagen ({exc}) – Rollback erfolgreich ausgeführt"
        ) from exc


def uebernehmen(ordner, ersetzen=False, quelle=None, agenten_bootstrap=False, projekt_root=None, geschrieben=None):
    try:
        _paket_wurzel_pruefen(ordner, PAKET)
    except ValueError as fehler_wurzel:
        return VERWEIGERT, [str(fehler_wurzel)]
    quelle = quelle if quelle is not None else quelle_lesen(unsauber_erlauben=True)
    ordner_existierte = ordner.exists()
    ordner.mkdir(parents=True, exist_ok=True)
    manifest, fehler = manifest_lesen(ordner)
    if not ersetzen:
        gruende = _verweigern(ordner, manifest, fehler, quelle["hashes"], quelle.get("version"))
        if gruende:
            if not ordner_existierte and not any(ordner.iterdir()):
                ordner.rmdir()
            return VERWEIGERT, gruende

    # Phase 1: Vollständige Vorbereitung der Sicherung (vor Beginn jeder Mutation)
    bootstrap_tx = None
    if agenten_bootstrap:
        try:
            root_dir = ermittle_projekt_root(ordner, projekt_root)
            bootstrap_tx = BootstrapTransaction(root_dir, ordner, ersetzen=ersetzen)
            bootstrap_tx.prepare()
        except ValueError as fehler_bootstrap:
            if not ordner_existierte and not any(ordner.iterdir()):
                ordner.rmdir()
            return VERWEIGERT, [f"Agenten-Bootstrap abgewiesen: {fehler_bootstrap}"]

    backup_temp = tempfile.TemporaryDirectory(prefix="glide-shell-backup-")
    backup_ordner = pathlib.Path(backup_temp.name)
    try:
        for item in ordner.iterdir():
            if item.name == "__pycache__":
                continue
            ziel_backup = backup_ordner / item.name
            if item.is_symlink():
                ziel_backup.symlink_to(os.readlink(item))
            elif item.is_file():
                shutil.copy2(item, ziel_backup)
            elif item.is_dir():
                shutil.copytree(item, ziel_backup, symlinks=True)

        quell_namen = {p.name for p in ordner.iterdir() if p.name != "__pycache__"}
        backup_namen = {p.name for p in backup_ordner.iterdir()}
        if quell_namen != backup_namen:
            raise RuntimeError(f"Snapshot unvollständig: {quell_namen - backup_namen} fehlt im Backup")
    except BaseException as fehler_snapshot:
        backup_temp.cleanup()
        if not ordner_existierte and not any(ordner.iterdir()):
            ordner.rmdir()
        if isinstance(fehler_snapshot, (KeyboardInterrupt, SystemExit)):
            raise fehler_snapshot
        return ABWEICHUNG, [f"Sicherung fehlgeschlagen ({fehler_snapshot}) – Zielordner unverändert beibehalten"]

    # Phase 2: Mutation des Zielordners mit garantierter Rollback-Möglichkeit
    try:
        alt = manifest["dateien"] if manifest and not fehler else {}
        vorhanden = sorted(p.name for p in ordner.iterdir() if p.name not in (MANIFEST, "__pycache__"))
        meldungen = []

        # Schritt 1: Quell-Dateien schreiben
        for name, inhalt in quelle["dateien"].items():
            if geschrieben is not None:
                geschrieben.add(name)
            schreiben_atomar(ordner / pathlib.PurePosixPath(name), inhalt)

        # Schritt 2: Veraltete Shell-Dateien entfernen
        for name in sorted(set(alt) - set(quelle["dateien"])):
            (ordner / pathlib.PurePosixPath(name)).unlink(missing_ok=True)
            meldungen.append(f"{name}: entfernt (nicht mehr Teil der Shell)")
        asset_dir = ordner / ASSET_ORDNER
        if asset_dir.is_dir() and not asset_dir.is_symlink() and not any(asset_dir.iterdir()):
            asset_dir.rmdir()

        # Schritt 3: Fremde Dateien beibehalten
        verwaltet_top = {n.split("/", 1)[0] for n in set(quelle["dateien"]) | set(alt)}
        fremd = sorted(n for n in vorhanden if n not in verwaltet_top)
        meldungen.extend(f"{name}: bleibt stehen (kein Teil der Shell)" for name in fremd)

        # Schritt 4: Manifest schreiben
        daten = {"paket": PAKET, "shell_version": quelle["version"], "glide_system_version": quelle["system"],
                 "quell_commit": quelle["commit"], "quelle_unveraendert": quelle["unveraendert"],
                 "lizenz": "MPL-2.0", "dateien": quelle["hashes"]}
        if quelle.get("snapshot"):
            daten["framework_snapshot"] = quelle["snapshot"]
        if geschrieben is not None:
            geschrieben.add(MANIFEST)
        schreiben_atomar(ordner / MANIFEST, (json.dumps(daten, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))

        # Schritt 5: Verifizierung des Ergebnisses
        abw = [f"{name}: {art} nach dem Kopieren" for name, art in pruefen(ordner, quelle["hashes"])[1] if art != "aktuell"]
        if abw:
            raise RuntimeError("; ".join(abw))

        herkunft = (quelle["commit"] or "ohne Git")[:12] + ("" if quelle["unveraendert"] is not False else " + lokale Änderungen")
        meldungen.append(f"glide_shell {quelle['version']} ({herkunft}) mit {len(quelle['dateien'])} Dateien nach {ordner}")
        if bootstrap_tx is not None:
            meldungen.extend(bootstrap_tx.execute())
        return OK, meldungen

    except BaseException as fehler_kopie:
        # Rollback: Zustand exakt aus dem verifizierten Backup wiederherstellen
        rollback_fehler = []
        if bootstrap_tx is not None:
            b_errors = bootstrap_tx.rollback()
            if b_errors:
                rollback_fehler.extend([f"Bootstrap-Rollback: {e}" for e in b_errors])

        try:
            if not ordner_existierte and not any(backup_ordner.iterdir()):
                shutil.rmtree(ordner, ignore_errors=False)
            else:
                backup_namen = {p.name for p in backup_ordner.iterdir()}
                for item in list(ordner.iterdir()):
                    if item.name == "__pycache__":
                        continue
                    if item.name not in backup_namen:
                        if item.is_dir() and not item.is_symlink():
                            shutil.rmtree(item)
                        else:
                            item.unlink()
                for item in backup_ordner.iterdir():
                    ziel_item = ordner / item.name
                    if item.is_symlink():
                        ziel_item.unlink(missing_ok=True)
                        ziel_item.symlink_to(os.readlink(item))
                    elif item.is_file():
                        shutil.copy2(item, ziel_item)
                    elif item.is_dir():
                        if ziel_item.exists():
                            if ziel_item.is_symlink():
                                ziel_item.unlink()
                            else:
                                shutil.rmtree(ziel_item)
                        shutil.copytree(item, ziel_item, symlinks=True)

                # Integritätsprüfung nach Rollback von ordner
                for item in backup_ordner.iterdir():
                    ziel_item = ordner / item.name
                    if item.is_symlink():
                        if not ziel_item.is_symlink() or os.readlink(ziel_item) != os.readlink(item):
                            rollback_fehler.append(f"Shell-Rollback: {item.name} Symlink weicht nach Wiederherstellung ab")
                    elif item.is_file():
                        if not ziel_item.is_file() or sha(ziel_item) != sha(item):
                            rollback_fehler.append(f"Shell-Rollback: {item.name} Datei weicht nach Wiederherstellung ab")
        except Exception as fehler_rollback:
            rollback_fehler.append(f"Shell-Rollback fehlgeschlagen ({fehler_rollback})")

        if isinstance(fehler_kopie, (KeyboardInterrupt, SystemExit)):
            raise fehler_kopie

        if rollback_fehler:
            return ABWEICHUNG, [
                f"Übernahme fehlgeschlagen ({fehler_kopie}) und Rollback unvollständig: {'; '.join(rollback_fehler)}"
            ]
        return ABWEICHUNG, [f"Übernahme fehlgeschlagen ({fehler_kopie}) – Rollback ausgeführt (Zustand vollständig wiederhergestellt)"]

    finally:
        backup_temp.cleanup()


def zielordner(text):
    roh = pathlib.Path(text).expanduser()
    ordner = (roh.parent.resolve() / roh.name) if roh.name == PAKET else (roh.resolve() / PAKET)
    quelle = QUELLE.resolve()
    pruef_ordner = ordner.resolve()
    if pruef_ordner == quelle or quelle in pruef_ordner.parents or (REPO / "src").resolve() in pruef_ordner.parents:
        return None
    return ordner


def _pruefen_ausgeben(ordner, quelle, agenten_bootstrap=False, projekt_root=None):
    if not ordner.is_dir():
        print(f"{ordner}: keine Kopie vorhanden")
        return ABWEICHUNG
    manifest, zeilen = pruefen(ordner, quelle["hashes"])
    stand = manifest.get("shell_version") if manifest else "ohne gültiges Manifest"
    print(f"Kopie {stand}, Quelle {quelle['version']} ({(quelle['commit'] or 'ohne Git')[:12]})")
    for name, art in zeilen:
        print(f"  {name}: {art}")
    shell_ok = OK if manifest and all(art == "aktuell" for _, art in zeilen) else ABWEICHUNG

    bootstrap_ok = OK
    if agenten_bootstrap:
        root_dir = ermittle_projekt_root(ordner, projekt_root)
        print(f"Agenten-Bootstrap ({root_dir}):")
        b_ergebnisse = pruefe_bootstrap(root_dir, ordner)
        for rel_name, (status, detail) in b_ergebnisse.items():
            print(f"  {rel_name}: {status} ({detail})")
            if status not in ("korrekt verwaltet", "gültig angepasst"):
                bootstrap_ok = ABWEICHUNG

    return OK if (shell_ok == OK and bootstrap_ok == OK) else ABWEICHUNG


# --- Glide Bento neben der Shell (Shell 0.7.0, Bento 0.3.0, Master-Serie Teil 02) ---------------------------
#
# `--mit-bento` übernimmt zusätzlich `src/glide/glide_bento` nach `<Ziel>/glide_bento` (neben `glide_shell`)
# und schreibt `BENTO_MANIFEST.json` mit Bento-Version, verlangter Shell-Mindestversion, Quell-Commit und
# SHA-256 jeder Datei. Vor dem Schreiben prüft das Werkzeug mit `glide_shell.compat` der Quelle, ob die
# übernommene Shell zu `SHELL_MIN_VERSION` passt; eine inkompatible Kombination wird nicht angelegt.

BENTO_QUELLE = (CHECKPOINT / "src" / "glide_bento") if CHECKPOINT_MODUS else REPO / "src" / "glide" / "glide_bento"
BENTO_PAKET = "glide_bento"
BENTO_MANIFEST = "BENTO_MANIFEST.json"


def _konstante(text, name):
    try:
        baum = ast.parse(text)
    except SyntaxError:
        return None
    for knoten in baum.body:
        if (isinstance(knoten, ast.Assign) and isinstance(knoten.value, ast.Constant)
                and any(getattr(z, "id", None) == name for z in knoten.targets)):
            return knoten.value.value
    return None


def _compat_modul():
    import importlib.util
    spec = importlib.util.spec_from_file_location("_glide_shell_compat_quelle", QUELLE / "compat.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def bento_quelle_lesen(commit=None):
    """Bento-Dateien der Arbeitskopie oder eines Commits mit Version und Shell-Mindestversion."""
    if commit:
        lauf = _git("rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}")
        if not lauf or lauf.returncode != 0:
            raise QuellFehler(f"{commit}: Commit unbekannt")
        commit = lauf.stdout.strip()
        praefix = _git("rev-parse", "--show-prefix").stdout.strip()
        ordner = f"{praefix}src/glide/glide_bento/"
        liste = _git("ls-tree", "--full-tree", "--name-only", commit, ordner)
        namen = sorted(pathlib.PurePosixPath(z).name for z in liste.stdout.splitlines()
                       if pathlib.PurePosixPath(z).suffix in ANTEILE and pathlib.PurePosixPath(z).name not in MANIFEST_NAMEN)
        dateien = {n: _git_datei(commit, ordner + n) for n in namen}
    else:
        if not (BENTO_QUELLE / "__init__.py").is_file():
            raise QuellFehler(f"{BENTO_QUELLE}: Bento-Quelle fehlt")
        dateien = {p.name: p.read_bytes() for p in sorted(BENTO_QUELLE.iterdir())
                   if p.is_file() and p.suffix in ANTEILE and p.name not in MANIFEST_NAMEN}
        commit = quell_commit()
    if "__init__.py" not in dateien:
        raise QuellFehler("Bento-Quelle ohne __init__.py")
    kopf = dateien["__init__.py"].decode("utf-8")
    version, minimum = _konstante(kopf, "BENTO_VERSION"), _konstante(kopf, "SHELL_MIN_VERSION")
    if not (isinstance(version, str) and SEMVER.fullmatch(version)):
        raise QuellFehler("BENTO_VERSION fehlt oder ist kein SemVer")
    if not (isinstance(minimum, str) and SEMVER.fullmatch(minimum)):
        raise QuellFehler("SHELL_MIN_VERSION fehlt oder ist kein SemVer")
    return {"dateien": dateien, "commit": commit, "version": version, "shell_min": minimum,
            "hashes": {n: sha_bytes(i) for n, i in dateien.items()}}


def bento_kompatibel(shell_ordner, shell_min):
    """(True, Text) wenn die Shell-Kopie unter `shell_ordner` zu `shell_min` passt."""
    kopf = (shell_ordner / "__init__.py").read_text(encoding="utf-8")
    version = _konstante(kopf, "SHELL_VERSION")
    seit = _konstante(kopf, "SHELL_COMPAT_SINCE") or version
    if not (isinstance(version, str) and SEMVER.fullmatch(version)):
        return False, "Shell-Kopie ohne gültige SHELL_VERSION"
    ok = _compat_modul().compatible(version, shell_min, seit)
    return ok, f"Shell {version} (kompatibel seit {seit}), Bento verlangt {shell_min}"


def bento_pruefen(shell_ordner):
    """Zeilen (Name, Zustand) für die Bento-Kopie neben `shell_ordner`."""
    ziel = shell_ordner.parent / BENTO_PAKET
    pfad = ziel / BENTO_MANIFEST
    if not pfad.is_file():
        return None, [(BENTO_MANIFEST, "fehlt")]
    try:
        manifest = json.loads(pfad.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, [(BENTO_MANIFEST, "ungültig")]
    zeilen = []
    for name, wert in sorted((manifest.get("dateien") or {}).items()):
        datei = ziel / name
        if not datei.is_file():
            zeilen.append((name, "fehlt"))
        else:
            zeilen.append((name, "aktuell" if sha(datei) == wert else "verändert"))
    ok, text = bento_kompatibel(shell_ordner, manifest.get("shell_min_version", "0.0.0"))
    zeilen.append(("Shell-Kompatibilität", "aktuell" if ok else f"inkompatibel: {text}"))
    return manifest, zeilen


def bento_uebernehmen(shell_ordner, quelle, ersetzen=False, geschrieben=None):
    ziel = shell_ordner.parent / BENTO_PAKET
    try:
        _paket_wurzel_pruefen(shell_ordner, PAKET)
        _paket_wurzel_pruefen(ziel, BENTO_PAKET)
    except ValueError as fehler_wurzel:
        return VERWEIGERT, [str(fehler_wurzel)]
    ok, text = bento_kompatibel(shell_ordner, quelle["shell_min"])
    if not ok:
        return QUELLFEHLER, [f"Bento {quelle['version']} nicht übernommen: {text}"]
    if ziel.exists() and not ersetzen:
        manifest, zeilen = bento_pruefen(shell_ordner)
        if manifest is None and any(ziel.iterdir()):
            return VERWEIGERT, [f"{ziel}: Ordner ohne gültiges {BENTO_MANIFEST} – mit --ersetzen bewusst überschreiben"]
        veraendert = [n for n, art in zeilen if art == "verändert"]
        if veraendert:
            return VERWEIGERT, [f"{ziel}: lokal verändert ({', '.join(veraendert)}) – mit --ersetzen überschreiben"]
    ziel.mkdir(parents=True, exist_ok=True)
    alt = {}
    if (ziel / BENTO_MANIFEST).is_file():
        try:
            alt = json.loads((ziel / BENTO_MANIFEST).read_text(encoding="utf-8")).get("dateien") or {}
        except ValueError:
            alt = {}
    for name in alt:
        if name not in quelle["dateien"] and (ziel / name).is_file():
            (ziel / name).unlink()
    for name, inhalt in quelle["dateien"].items():
        if geschrieben is not None:
            geschrieben.add(name)
        schreiben_atomar(ziel / name, inhalt)
    daten = {"paket": BENTO_PAKET, "bento_version": quelle["version"], "shell_min_version": quelle["shell_min"],
             "quell_commit": quelle["commit"], "lizenz": "MPL-2.0", "dateien": quelle["hashes"]}
    if geschrieben is not None:
        geschrieben.add(BENTO_MANIFEST)
    schreiben_atomar(ziel / BENTO_MANIFEST, (json.dumps(daten, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return OK, [f"Bento {quelle['version']} nach {ziel} übernommen ({text})"]


# --- E02: Sicherung vor einer Aktualisierung, Rückkehr und Host-Vertrag (Shell 0.10.0) -----------------------
#
# `--sicherung DIR` legt vor dem Schreiben eine vollständige Kopie der vorhandenen `glide_shell`- und
# `glide_bento`-Ordner mit `SICHERUNG.json` (Versionen, SHA-256 je Datei) unter DIR an. `--zurueck SICHERUNG`
# prüft diese Prüfsummen und stellt genau diesen Stand wieder her; Dateien des Hosts, die in keinem Manifest
# stehen, bleiben unberührt. Vor jeder Übernahme prüft das Werkzeug mit der Regel `host-api` der
# Quell-Konformitätsprüfung, ob Host-Module Namen aus Shell-Modulen importieren, die die neue Fassung nicht
# hat; dann wird ohne `--ersetzen` nicht übernommen.

SICHERUNG = "SICHERUNG.json"


def _conformance_modul():
    import importlib.util
    spec = importlib.util.spec_from_file_location("_glide_shell_conformance_quelle", QUELLE / "conformance.py")
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


_HOST_SKIP_DIRS = frozenset({
    "glide_shell", "glide_bento", "__pycache__", ".git",
    ".venv", "venv", "build", "dist", "node_modules", ".tox", ".pytest_cache",
})


def host_vertrag(ordner, shell_dir=QUELLE, auslassen=()):
    """Befunde der Regel `host-api` für alle Host-Module unter `ordner.parent` gegen `shell_dir`.

    `auslassen` nennt Ordner oder Dateien relativ zu `ordner.parent`, die keinen
    Host-Code enthalten, etwa Messdaten mit der Endung `.py`.
    """
    ausgelassen = [pathlib.PurePosixPath(str(a).replace("\\", "/")) for a in auslassen]
    modul = _conformance_modul()
    wurzel = ordner.parent.resolve()
    kandidaten = []
    for muster in ("*.py", "*.pyw"):
        for pfad in wurzel.rglob(muster):
            if pfad.is_symlink():
                continue
            rel = pfad.relative_to(wurzel)
            if any(teil in _HOST_SKIP_DIRS for teil in rel.parts[:-1]):
                continue
            if any(pathlib.PurePosixPath(rel.as_posix()).is_relative_to(a) for a in ausgelassen):
                continue
            try:
                aufgeloest = pfad.resolve(strict=True)
            except OSError:
                continue
            if not aufgeloest.is_relative_to(wurzel):
                continue
            kandidaten.append(pfad)
    befunde = []
    for datei in sorted(set(kandidaten)):
        try:
            befunde.extend(modul.host_api_findings(shell_dir, datei))
        except (SyntaxError, ValueError) as fehler:  # ValueError: Nullbytes, falsche Kodierung
            befunde.append(modul.Finding("host-api", str(datei), getattr(fehler, "lineno", 0) or 0,
                                         f"host module cannot be parsed ({getattr(fehler, 'msg', fehler)}); "
                                         "kein Host-Code: mit --host-auslassen ausnehmen"))
    return befunde


def _ist_link_oder_reparse(pfad):
    if pfad.is_symlink():
        return True
    if hasattr(os.path, "isjunction") and os.path.isjunction(pfad):
        return True
    if sys.platform == "win32":
        try:
            st = pfad.lstat()
            if getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400):
                return True
        except OSError:
            pass
    return False


def _paket_wurzel_pruefen(pfad, paket_name):
    """Lehnt Symlinks, Junctions, Reparse Points und Nicht-Verzeichnisse als Paket-Root frühzeitig ab."""
    if _ist_link_oder_reparse(pfad):
        raise ValueError(
            f"{pfad}: verknüpftes Paket-Hauptverzeichnis ({paket_name}) ist unzulässig "
            "(Symlink/Junction/Reparse-Point wird zum Schutz externer Ziele abgelehnt)"
        )
    if pfad.exists() and not pfad.is_dir():
        raise ValueError(f"{pfad}: Paket-Hauptverzeichnis ({paket_name}) ist kein Verzeichnis")


def _paket_bestand_inventar(ordner):
    """Ermittelt reguläre Dateien (mit SHA-256), Symlinks/Links (mit Ziel) und Verzeichnisse ohne Link-Abstieg."""
    dateien = {}
    symlinks = {}
    ordner_menge = set()
    if _ist_link_oder_reparse(ordner):
        raise ValueError(
            f"{ordner}: verknüpftes Paket-Hauptverzeichnis ist unzulässig "
            "(Symlink/Junction/Reparse-Point wird zum Schutz externer Ziele abgelehnt)"
        )
    if not ordner.is_dir():
        return dateien, symlinks, ordner_menge

    def _walk(aktuell):
        for kind in sorted(aktuell.iterdir(), key=lambda p: p.name):
            rel = kind.relative_to(ordner).as_posix()
            if "__pycache__" in kind.relative_to(ordner).parts:
                continue
            if _ist_link_oder_reparse(kind):
                try:
                    ziel = os.readlink(kind)
                except OSError:
                    ziel = ""
                ist_dir_link = False
                if hasattr(os.path, "isjunction") and os.path.isjunction(kind):
                    ist_dir_link = True
                else:
                    try:
                        ist_dir_link = kind.is_dir()
                    except OSError:
                        ist_dir_link = False
                symlinks[rel] = {"ziel": ziel, "ist_dir": ist_dir_link}
            elif kind.is_dir():
                ordner_menge.add(rel)
                _walk(kind)
            elif kind.is_file():
                dateien[rel] = sha(kind)

    _walk(ordner)
    return dateien, symlinks, ordner_menge


def _dateien_mit_hash(ordner):
    return _paket_bestand_inventar(ordner)[0]


def _ordner_menge(ordner):
    return _paket_bestand_inventar(ordner)[2]


def _eintraege_menge(ordner):
    dateien, symlinks, _ = _paket_bestand_inventar(ordner)
    return set(dateien) | set(symlinks)


def sicherung_anlegen(ordner, basis):
    """Vorhandene Shell- und Bento-Kopie nach `basis/<Zeitstempel>` sichern; liefert den Sicherungsordner."""
    import datetime as _dt
    _paket_wurzel_pruefen(ordner, PAKET)
    _paket_wurzel_pruefen(ordner.parent / BENTO_PAKET, BENTO_PAKET)
    basis = pathlib.Path(basis).expanduser().resolve()
    if ordner.resolve() in basis.parents or basis == ordner.resolve() or ordner.parent.resolve() == basis:
        raise ValueError("Sicherungsordner darf nicht im Zielordner liegen")
    stempel = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    ziel = basis / f"framework-{stempel}"
    nummer = 1
    while ziel.exists():
        nummer += 1
        ziel = basis / f"framework-{stempel}-{nummer}"
    daten = {"format": "glide-framework-sicherung", "version": 1, "pakete": {}}
    for paket, manifest_name, version_schluessel in ((PAKET, MANIFEST, "shell_version"),
                                                      (BENTO_PAKET, BENTO_MANIFEST, "bento_version")):
        quelle_dir = ordner.parent / paket
        if not quelle_dir.is_dir():
            continue
        dateien, symlinks, _ = _paket_bestand_inventar(quelle_dir)
        (ziel / paket).mkdir(parents=True, exist_ok=True)
        for rel in dateien:
            kopie = ziel / paket / pathlib.PurePosixPath(rel)
            kopie.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(quelle_dir / pathlib.PurePosixPath(rel), kopie)
        version = None
        try:
            version = json.loads((quelle_dir / manifest_name).read_text(encoding="utf-8")).get(version_schluessel)
        except (OSError, ValueError):
            pass
        daten["pakete"][paket] = {
            "version": version,
            "dateien": _dateien_mit_hash(ziel / paket),
            "symlinks": symlinks,
        }
    if not daten["pakete"]:
        raise ValueError(f"{ordner}: keine Framework-Kopie zum Sichern")
    for paket, eintrag in daten["pakete"].items():
        if _dateien_mit_hash(ordner.parent / paket) != eintrag["dateien"]:
            shutil.rmtree(ziel, ignore_errors=True)
            raise RuntimeError(f"Sicherung von {paket} weicht vom Original ab")
    schreiben_atomar(ziel / SICHERUNG, (json.dumps(daten, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return ziel


def _bento_fuer_rueckkehr_pruefen(ziel):
    """Nur eine unveränderte, vollständig verwaltete Bento-Kopie entfernen."""
    manifest_pfad = ziel / BENTO_MANIFEST
    if ziel.is_symlink() or manifest_pfad.is_symlink() or not manifest_pfad.is_file():
        raise ValueError(f"{ziel}: Bento-Kopie ohne verwaltetes Manifest")
    manifest = json.loads(manifest_pfad.read_text(encoding="utf-8"))
    dateien = manifest.get("dateien")
    if manifest.get("paket") != BENTO_PAKET or not isinstance(dateien, dict) or not dateien:
        raise ValueError(f"{ziel}: Bento-Manifest ungültig")
    erwartet = {**dateien, BENTO_MANIFEST: sha(manifest_pfad)}
    eintraege = {pfad.name: pfad for pfad in ziel.iterdir()}
    cache = eintraege.pop("__pycache__", None)
    if cache is not None and (
        cache.is_symlink() or not cache.is_dir()
        or any(p.is_symlink() or not p.is_file() or p.suffix != ".pyc" for p in cache.iterdir())
    ):
        raise ValueError(f"{ziel}: Bento-Cache enthält fremde Einträge")
    if eintraege.keys() != erwartet.keys() or any(
        p.is_symlink() or not p.is_file() or sha(p) != erwartet[name] for name, p in eintraege.items()
    ):
        raise ValueError(f"{ziel}: Bento-Kopie verändert oder enthält fremde Dateien")


def _sicherung_laden_und_pruefen(sicherung):
    sicherung = pathlib.Path(sicherung).expanduser().resolve()
    daten = json.loads((sicherung / SICHERUNG).read_text(encoding="utf-8"))
    pakete = daten.get("pakete")
    if (daten.get("format") != "glide-framework-sicherung" or not isinstance(pakete, dict)
            or not pakete or pakete.keys() - {PAKET, BENTO_PAKET}):
        raise ValueError(f"{sicherung}: keine Framework-Sicherung")
    for paket, eintrag in pakete.items():
        if not isinstance(eintrag, dict) or not isinstance(eintrag.get("dateien"), dict):
            raise ValueError(f"{sicherung}: Eintrag für {paket} ungültig")
        if "symlinks" in eintrag and not isinstance(eintrag["symlinks"], dict):
            raise ValueError(f"{sicherung}: Symlink-Eintrag für {paket} ungültig")
        if _dateien_mit_hash(sicherung / paket) != eintrag["dateien"]:
            raise ValueError(f"{sicherung / paket}: Sicherung beschädigt oder verändert – nichts wiederhergestellt")
    return sicherung, pakete


def sicherung_zurueckspielen(sicherung, ordner, transaktions_dateien=None, vorher_ordner=None):
    """Stand aus `sicherung` nach geprüften Prüfsummen wiederherstellen; liefert Meldungen."""
    _paket_wurzel_pruefen(ordner, PAKET)
    bento = ordner.parent / BENTO_PAKET
    _paket_wurzel_pruefen(bento, BENTO_PAKET)
    sicherung, pakete = _sicherung_laden_und_pruefen(sicherung)
    if BENTO_PAKET in pakete or not (bento.exists() or _ist_link_oder_reparse(bento)):
        return _pakete_wiederherstellen(
            sicherung, ordner, pakete, transaktions_dateien=transaktions_dateien, vorher_ordner=vorher_ordner
        )

    _bento_fuer_rueckkehr_pruefen(bento)
    # Auf demselben Dateisystem verschieben. Falls die Shell-Rückkehr
    # scheitert, die vorhandene Bento-Kopie wieder an ihren Platz bringen.
    with tempfile.TemporaryDirectory(prefix=".glide-rueckkehr-", dir=ordner.parent) as tmp:
        beiseite = pathlib.Path(tmp) / BENTO_PAKET
        bento.rename(beiseite)
        try:
            meldungen = _pakete_wiederherstellen(
                sicherung, ordner, pakete, transaktions_dateien=transaktions_dateien, vorher_ordner=vorher_ordner
            )
        except BaseException:
            beiseite.rename(bento)
            raise
    return [*meldungen, "Erstmals übernommenes glide_bento entfernt"]


def _pakete_wiederherstellen(sicherung, ordner, pakete, transaktions_dateien=None, vorher_ordner=None):
    meldungen = []
    for paket, eintrag in pakete.items():
        ziel = ordner.parent / paket
        _paket_wurzel_pruefen(ziel, paket)
        ziel.mkdir(parents=True, exist_ok=True)
        gesicherte_symlinks = eintrag.get("symlinks") or {}
        manifest_name = MANIFEST if paket == PAKET else BENTO_MANIFEST
        aktuell = {}
        try:
            aktuell = json.loads((ziel / manifest_name).read_text(encoding="utf-8")).get("dateien") or {}
        except (OSError, ValueError):
            pass
        zu_entfernen = set(aktuell)
        if transaktions_dateien and paket in transaktions_dateien:
            zu_entfernen |= set(transaktions_dateien[paket])
        for name in sorted(zu_entfernen):
            if name not in eintrag["dateien"] and name not in gesicherte_symlinks:
                kandidat = ziel / pathlib.PurePosixPath(name)
                if kandidat.is_file() or kandidat.is_symlink():
                    kandidat.unlink()
        if transaktions_dateien and paket in transaktions_dateien:
            erlaubte_ordner = (vorher_ordner or {}).get(paket, set())
            for rel_u in sorted(_ordner_menge(ziel), key=lambda r: r.count("/"), reverse=True):
                unterordner = ziel / pathlib.PurePosixPath(rel_u)
                if rel_u not in erlaubte_ordner and not any(unterordner.iterdir()):
                    unterordner.rmdir()
        else:
            asset_dir = ziel / ASSET_ORDNER
            if asset_dir.is_dir() and not asset_dir.is_symlink() and not any(asset_dir.iterdir()):
                asset_dir.rmdir()
        for name in eintrag["dateien"]:
            schreiben_atomar(ziel / pathlib.PurePosixPath(name), (sicherung / paket / pathlib.PurePosixPath(name)).read_bytes())
        for rel, info in sorted(gesicherte_symlinks.items()):
            dest = ziel / pathlib.PurePosixPath(rel)
            link_ziel = info.get("ziel", "") if isinstance(info, dict) else str(info)
            ist_dir = bool(info.get("ist_dir", False)) if isinstance(info, dict) else False
            aktuell_ziel = None
            if _ist_link_oder_reparse(dest):
                try:
                    aktuell_ziel = os.readlink(dest)
                except OSError:
                    aktuell_ziel = None
            aktuell_norm = aktuell_ziel.removeprefix("\\\\?\\") if isinstance(aktuell_ziel, str) else None
            erwartet_norm = link_ziel.removeprefix("\\\\?\\")
            if not _ist_link_oder_reparse(dest) or aktuell_norm != erwartet_norm:
                if dest.exists() or _ist_link_oder_reparse(dest):
                    if dest.is_dir() and not _ist_link_oder_reparse(dest):
                        shutil.rmtree(dest)
                    else:
                        dest.unlink()
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.symlink_to(link_ziel, target_is_directory=ist_dir)
        if any(
            not (ziel / pathlib.PurePosixPath(n)).is_file() or sha(ziel / pathlib.PurePosixPath(n)) != h
            for n, h in eintrag["dateien"].items()
        ):
            raise RuntimeError(f"{ziel}: Wiederherstellung unvollständig")
        if transaktions_dateien and paket in transaktions_dateien:
            verblieben = [
                n for n in (set(transaktions_dateien[paket]) - set(eintrag["dateien"]) - set(gesicherte_symlinks))
                if (ziel / pathlib.PurePosixPath(n)).exists() or _ist_link_oder_reparse(ziel / pathlib.PurePosixPath(n))
            ]
            if verblieben:
                raise RuntimeError(f"{ziel}: Transaktionsreste verblieben ({', '.join(sorted(verblieben))})")
        meldungen.append(f"{paket} {eintrag.get('version') or '?'} aus {sicherung} wiederhergestellt")
    return meldungen


def main(argv=None):
    parser = argparse.ArgumentParser(description="glide_shell in ein Folgeprojekt übernehmen oder eine Kopie prüfen")
    parser.add_argument("ziel", help="Quellordner des Folgeprojekts (oder dessen glide_shell-Ordner)")
    gruppe = parser.add_mutually_exclusive_group()
    gruppe.add_argument("--pruefen", action="store_true", help="nur prüfen, nichts schreiben")
    gruppe.add_argument("--ersetzen", action="store_true", help="lokale Änderungen bewusst überschreiben")
    gruppe.add_argument("--zurueck", metavar="SICHERUNG", help="Stand aus einer mit --sicherung angelegten Sicherung wiederherstellen")
    parser.add_argument("--sicherung", metavar="ORDNER",
                        help="vorhandene Shell-/Bento-Kopie vor dem Schreiben vollständig nach ORDNER sichern (Rückkehr mit --zurueck)")
    parser.add_argument("--commit", metavar="REV", help="Shell aus diesem Commit statt aus der Arbeitskopie lesen")
    parser.add_argument("--unsauber-erlauben", action="store_true",
                        help="lokal veränderte Shell-Quelle bewusst übernehmen (im Manifest vermerkt)")
    parser.add_argument("--agenten-bootstrap", "--agent-bootstrap", action="store_true",
                        help="erstellt minimale AGENTS.md und Skills für lokale KI-Agenten im Projektordner")
    parser.add_argument("--projekt-root", "--project-root", metavar="PFAD",
                        help="Projektwurzel des Folgeprojekts für den Agenten-Bootstrap (Standard: automatisch ermittelt)")
    parser.add_argument("--mit-bento", "--with-bento", action="store_true",
                        help="glide_bento neben glide_shell übernehmen bzw. prüfen (BENTO_MANIFEST.json, Shell-Kompatibilität)")
    parser.add_argument("--host-auslassen", action="append", default=[], metavar="PFAD",
                        help="Ordner oder Datei ohne Host-Code, relativ zum Quellordner; mehrfach möglich")
    args = parser.parse_args(argv)
    ordner = zielordner(args.ziel)
    if ordner is None:
        print("Ziel liegt im Glide-Quellbaum; Folgeprojekte übernehmen die Shell in ihren eigenen Ordner")
        return VERWEIGERT

    try:
        _paket_wurzel_pruefen(ordner, PAKET)
        bento_pfad_vorab = ordner.parent / BENTO_PAKET
        if args.mit_bento or args.zurueck or _ist_link_oder_reparse(bento_pfad_vorab):
            _paket_wurzel_pruefen(bento_pfad_vorab, BENTO_PAKET)
    except ValueError as fehler:
        print(f"Paket-Hauptverzeichnis abgewiesen: {fehler}")
        return VERWEIGERT

    if args.zurueck:
        try:
            for zeile in sicherung_zurueckspielen(args.zurueck, ordner):
                print(zeile)
        except (OSError, ValueError, RuntimeError) as fehler:
            print(f"Rückkehr abgewiesen: {fehler}")
            return VERWEIGERT
        return OK

    projekt_root_dir = None
    if args.agenten_bootstrap or args.projekt_root:
        try:
            projekt_root_dir = ermittle_projekt_root(ordner, args.projekt_root)
        except ValueError as fehler:
            print(f"Projektwurzel unzulässig: {fehler}")
            return VERWEIGERT

    try:
        quelle = quelle_lesen(args.commit, args.unsauber_erlauben or args.pruefen)
    except QuellFehler as fehler:
        print(f"Quelle unbrauchbar: {fehler}")
        return QUELLFEHLER
    befunde = host_vertrag(ordner, auslassen=args.host_auslassen) if args.commit is None else []
    if args.host_auslassen:
        print("Host-Prüfung ohne: " + ", ".join(args.host_auslassen))
    if args.pruefen:
        code = _pruefen_ausgeben(ordner, quelle, agenten_bootstrap=args.agenten_bootstrap,
                                 projekt_root=projekt_root_dir)
        if befunde:
            print(f"Host-Vertrag gegen Quelle {quelle['version']}: {len(befunde)} Befund(e)")
            for befund in befunde:
                print(f"  {befund.path}:{befund.line}: {befund.message}")
            code = ABWEICHUNG
        if args.mit_bento:
            manifest, zeilen = bento_pruefen(ordner)
            print(f"Bento-Kopie {manifest.get('bento_version') if manifest else 'ohne gültiges Manifest'}")
            for name, art in zeilen:
                print(f"  {name}: {art}")
            if not manifest or any(art != "aktuell" for _, art in zeilen):
                code = ABWEICHUNG
        return code
    if befunde and not args.ersetzen:
        print(f"Host-Module nutzen Namen, die Shell {quelle['version']} nicht hat – erst den Host anpassen "
              "oder mit --ersetzen bewusst übernehmen:")
        for befund in befunde:
            print(f"  {befund.path}:{befund.line}: {befund.message}")
        return VERWEIGERT
    bento_quelle = None
    if args.mit_bento:
        try:
            bento_quelle = bento_quelle_lesen(args.commit)
        except QuellFehler as fehler:
            print(f"Bento-Quelle unbrauchbar: {fehler}")
            return QUELLFEHLER
    hat_vorstand = ordner.is_dir() or (ordner.parent / BENTO_PAKET).is_dir()
    bento_vorher_vorhanden = (ordner.parent / BENTO_PAKET).is_dir()
    sicherungs_ordner = None
    auto_tempdir = None
    keep_auto_tempdir = False
    if args.sicherung and hat_vorstand:
        try:
            sicherungs_ordner = sicherung_anlegen(ordner, args.sicherung)
            print(f"Sicherung angelegt: {sicherungs_ordner} (Rückkehr mit --zurueck)")
        except (OSError, ValueError, RuntimeError) as fehler:
            print(f"Sicherung fehlgeschlagen, nichts übernommen: {fehler}")
            return ABWEICHUNG
    elif hat_vorstand:
        auto_tempdir = pathlib.Path(tempfile.mkdtemp(prefix="glide-framework-rollback-"))
        try:
            sicherungs_ordner = sicherung_anlegen(ordner, auto_tempdir)
        except (OSError, ValueError, RuntimeError) as fehler:
            shutil.rmtree(auto_tempdir, ignore_errors=True)
            print(f"Interne Rückfall-Sicherung fehlgeschlagen, nichts übernommen: {fehler}")
            return ABWEICHUNG
    vorher_eintraege = {PAKET: _eintraege_menge(ordner)}
    vorher_ordner = {PAKET: _ordner_menge(ordner)}
    if args.mit_bento:
        vorher_eintraege[BENTO_PAKET] = _eintraege_menge(ordner.parent / BENTO_PAKET)
        vorher_ordner[BENTO_PAKET] = _ordner_menge(ordner.parent / BENTO_PAKET)
    geschrieben_protokoll = {PAKET: set(), BENTO_PAKET: set()}
    try:
        kombinierter_bootstrap_tx = None
        if args.agenten_bootstrap and args.mit_bento:
            try:
                root_dir = ermittle_projekt_root(ordner, projekt_root_dir)
                kombinierter_bootstrap_tx = BootstrapTransaction(root_dir, ordner, ersetzen=args.ersetzen)
                kombinierter_bootstrap_tx.prepare()
            except ValueError as fehler_bootstrap:
                print(f"Agenten-Bootstrap abgewiesen: {fehler_bootstrap}")
                return VERWEIGERT
        rollback_noetig = False
        try:
            code, meldungen = uebernehmen(ordner, ersetzen=args.ersetzen, quelle=quelle,
                                          agenten_bootstrap=(args.agenten_bootstrap and not args.mit_bento),
                                          projekt_root=projekt_root_dir,
                                          geschrieben=geschrieben_protokoll[PAKET])
            for zeile in meldungen:
                print(zeile)
            if code != OK and sicherungs_ordner is not None:
                try:
                    s_daten = json.loads((pathlib.Path(sicherungs_ordner) / SICHERUNG).read_text(encoding="utf-8"))
                    shell_eintrag = (s_daten.get("pakete") or {}).get(PAKET)
                    if shell_eintrag and _dateien_mit_hash(ordner) != shell_eintrag["dateien"]:
                        rollback_noetig = True
                except (OSError, ValueError):
                    rollback_noetig = True
        except Exception as fehler:
            print(f"Shell-Übernahme abgebrochen ({fehler})")
            code = ABWEICHUNG
            rollback_noetig = True

        if code == OK and args.mit_bento:
            try:
                code, meldungen = bento_uebernehmen(ordner, bento_quelle, ersetzen=args.ersetzen,
                                                    geschrieben=geschrieben_protokoll[BENTO_PAKET])
                for zeile in meldungen:
                    print(zeile)
                if code != OK:
                    rollback_noetig = True
            except Exception as fehler:
                print(f"Bento-Übernahme abgebrochen ({fehler})")
                code = ABWEICHUNG
                rollback_noetig = True

        if code == OK and kombinierter_bootstrap_tx is not None:
            try:
                for zeile in kombinierter_bootstrap_tx.execute():
                    print(zeile)
            except Exception as fehler:
                print(f"Agenten-Bootstrap abgebrochen ({fehler})")
                b_errors = kombinierter_bootstrap_tx.rollback()
                if b_errors:
                    print(f"Bootstrap-Rollback unvollständig: {'; '.join(b_errors)}")
                code = ABWEICHUNG
                rollback_noetig = True

        transaktions_dateien = {
            paket: (geschrieben_protokoll[paket] - vorher_eintraege.get(paket, set()))
            for paket in (PAKET, BENTO_PAKET)
        }
        if rollback_noetig:
            if sicherungs_ordner is not None:
                bento_cleanup_fehler = None
                if args.mit_bento and not bento_vorher_vorhanden:
                    bento_pfad = ordner.parent / BENTO_PAKET
                    if bento_pfad.is_dir() and not bento_pfad.is_symlink():
                        try:
                            shutil.rmtree(bento_pfad)
                        except OSError as bento_err:
                            bento_cleanup_fehler = bento_err
                            if auto_tempdir is not None:
                                keep_auto_tempdir = True
                            print(
                                f"Rollback-Hinweis: Neues {BENTO_PAKET} konnte nicht entfernt werden "
                                f"({bento_err}); Sicherung bleibt erhalten unter: {sicherungs_ordner}"
                            )
                try:
                    if bento_cleanup_fehler is not None:
                        s_pfad, s_pakete = _sicherung_laden_und_pruefen(sicherungs_ordner)
                        rb_zeilen = _pakete_wiederherstellen(
                            s_pfad,
                            ordner,
                            s_pakete,
                            transaktions_dateien=transaktions_dateien,
                            vorher_ordner=vorher_ordner,
                        )
                    else:
                        rb_zeilen = sicherung_zurueckspielen(
                            sicherungs_ordner,
                            ordner,
                            transaktions_dateien=transaktions_dateien,
                            vorher_ordner=vorher_ordner,
                        )
                    for zeile in rb_zeilen:
                        print(f"Rollback: {zeile}")
                except (OSError, ValueError, RuntimeError) as rb_fehler:
                    if auto_tempdir is not None:
                        keep_auto_tempdir = True
                    print(
                        f"Rollback fehlgeschlagen ({rb_fehler}); "
                        f"Sicherung bleibt erhalten unter: {sicherungs_ordner}"
                    )
                if bento_cleanup_fehler is not None:
                    code = ABWEICHUNG
            else:
                try:
                    for pfad in (ordner.parent / BENTO_PAKET, ordner):
                        if pfad.is_dir() and not pfad.is_symlink():
                            shutil.rmtree(pfad)
                    print("Rollback: neu angelegte Shell-/Bento-Ordner nach Fehler entfernt")
                except OSError as fresh_err:
                    code = ABWEICHUNG
                    print(f"Rollback unvollständig ({fresh_err})")
        return code
    finally:
        if auto_tempdir is not None and not keep_auto_tempdir:
            shutil.rmtree(auto_tempdir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
