# SPDX-License-Identifier: MPL-2.0
"""E02: kontrollierte Aktualisierung einer vorhandenen Framework-Kopie (T376).

Ein künstliches Folgeprojekt erhält zuerst Shell 0.6.2 aus dem Commit, mit dem
STEPS und Chess & Chains laut E01 arbeiten (`7dcd8dc0`). Geprüft wird der Weg
auf den aktuellen Stand mit `shell_uebernehmen.py`:

1. Host-Modul im 0.6.2-Stil (nur damals öffentliche Namen) besteht die Regel
   `host-api` gegen die neue Shell; die Aktualisierung mit `--sicherung` legt
   eine geprüfte Sicherung an, schreibt Shell und Bento, Host-Dateien bleiben
   bytegleich, Konformität und Selbsttests der neuen Kopie sind grün.
2. Ein Host, der einen Namen importiert, den die Shell nicht hat, wird ohne
   `--ersetzen` abgewiesen; nichts wird geschrieben.
3. Herabstufung (ältere Quelle über neuere Kopie) wird abgewiesen.
4. Fehlende und manipulierte Dateien meldet `--pruefen`.
5. `--zurueck` stellt den 0.6.2-Stand bytegenau wieder her; eine veränderte
   Sicherung wird abgewiesen, ohne etwas zu schreiben.
6. Eine Bento-Kopie neben einer zu alten Shell wird nicht angelegt.

Seit 05.12.2026 zusätzlich `CheckpointReihenfolge`: `framework_checkpoint.py`
erzeugt Snapshot-Kennungen unabhängig von der Pfadsortierung des Systems
(Format 2) und prüft die dokumentierten Version-1-Kennungen E07 `75ec9e4f…`
und Folgeprojekte `8a63d166…` weiterhin auf jedem System.

Nur künstliche Daten, eigene Prozesse, Temp außerhalb der Arbeitskopie.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[2]
WERKZEUG = REPO / "scripts/pflege/shell_uebernehmen.py"
ALT = "7dcd8dc0"  # Shell 0.6.2 (V1.86), Stand der Folgeprojekte laut E01


def lauf(*args, cwd=None):
    e = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", str(WERKZEUG), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=600,
        cwd=cwd,
    )
    return e.returncode, (e.stdout or "") + (e.stderr or "")


def py(code, cwd):
    e = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", "-I", "-c", "import sys; sys.path.insert(0, '.'); " + code],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=600,
        cwd=cwd,
    )
    return e.returncode, (e.stdout or "") + (e.stderr or "")


def hashes(ordner):
    return {p.relative_to(ordner).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(ordner.rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def haupt():
    with tempfile.TemporaryDirectory(prefix="glide-akt-", ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        projekt = tmp / "folgeprojekt"
        src = projekt / "src"
        src.mkdir(parents=True)
        (projekt / "pyproject.toml").write_text("[project]\nname = 'probe'\n", encoding="utf-8")
        host = src / "probe_app.py"
        host.write_text("from glide_shell.app_host import AppHost, primary_shortcuts\n"
                        "from glide_shell import modal_session, window_lifetime\n"
                        "from glide_shell.custom_controls import GlideCheckbutton\n", encoding="utf-8")
        eigen = src / "fachlogik.py"
        eigen.write_text("TONLEITER = ('c', 'd', 'e')\n", encoding="utf-8")
        fach_vorher = hashes(src.parent)

        # Ausgangsstand 0.6.2 aus dem Commit der Folgeprojekte
        rc, out = lauf("--commit", ALT, str(src))
        assert rc == 0, out
        alt_manifest = json.loads((src / "glide_shell/SHELL_MANIFEST.json").read_text(encoding="utf-8"))
        assert alt_manifest["shell_version"] == "0.6.2", alt_manifest["shell_version"]
        stand_062 = hashes(src / "glide_shell")

        # 6. Bento verlangt Shell >= 0.7.0: neben 0.6.2 nicht anlegen
        rc, out = lauf("--commit", ALT, "--mit-bento", "--ersetzen", str(src))
        assert rc != 0 and not (src / "glide_bento").exists(), out
        import importlib.util
        spec = importlib.util.spec_from_file_location("_werkzeug", WERKZEUG)
        werkzeug = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(werkzeug)
        bento = werkzeug.bento_quelle_lesen()
        ok, text = werkzeug.bento_kompatibel(src / "glide_shell", bento["shell_min"])
        assert not ok and "0.6.2" in text, text
        code, meldungen = werkzeug.bento_uebernehmen(src / "glide_shell", bento)
        assert code == werkzeug.QUELLFEHLER and not (src / "glide_bento").exists(), meldungen

        # 2. Host mit einem Namen, den die Shell nicht hat
        falsch = src / "falsch.py"
        falsch.write_text("from glide_shell.app_host import AppHost, gibt_es_nicht\n", encoding="utf-8")
        rc, out = lauf("--mit-bento", "--unsauber-erlauben", str(src))
        assert rc == 2 and "gibt_es_nicht" in out, out
        assert hashes(src / "glide_shell") == stand_062, "abgewiesene Übernahme hat geschrieben"
        falsch.unlink()

        # 1. Aktualisierung mit Sicherung
        sicherungen = tmp / "sicherungen"
        rc, out = lauf("--mit-bento", "--unsauber-erlauben", "--sicherung", str(sicherungen), str(src))
        assert rc == 0, out
        neu = json.loads((src / "glide_shell/SHELL_MANIFEST.json").read_text(encoding="utf-8"))
        sys.path.insert(0, str(REPO / "src/glide"))
        import glide_shell
        assert neu["shell_version"] == glide_shell.SHELL_VERSION, neu["shell_version"]
        assert (src / "glide_bento/BENTO_MANIFEST.json").is_file()
        sicherung = next(sicherungen.iterdir())
        assert hashes(sicherung / "glide_shell") == stand_062
        assert {k: v for k, v in hashes(src.parent).items() if not k.startswith("src/glide_")} == fach_vorher, \
            "Host-Fachdateien verändert"
        rc, out = py("from glide_shell import conformance; sys.exit(conformance.main(['.']))", src)
        assert rc == 0 and "conform" in out, out
        # E06/E06-M: Katalog, offizielle Markenressourcen, Symbole, Caches, Hintergrund und Bento-Visualisierungen.
        assert (src / "glide_shell/ECOSYSTEM_CATALOG.json").is_file(), "Katalogdatei fehlt in der Kopie"
        for asset in ("glide.svg", "glide.png", "steps.svg", "steps.png", "chess-and-chains.svg", "chess-and-chains.png"):
            assert (src / "glide_shell/brand_assets" / asset).is_file(), f"Markenressource fehlt in der Kopie: {asset}"
        rc, out = py("from glide_shell import software_catalog, symbols, resources, background, symbol_picker; "
                     "k = software_catalog.load_ecosystem(); assert not k.problems and len(k) == 3, k.problems; "
                     "assert all(k.logo_path(p) is not None and k.logo_path(p, prefer_png=True) is not None for p in k.products()); "
                     "import glide_bento.charts, glide_bento.data, glide_bento.marketing, glide_bento.gallery as g; "
                     "print(len(g.COMPOSITION_IDS))", src)
        assert rc == 0 and int(out.strip().splitlines()[-1]) >= 50, out
        for modul, erwartet in (("glide_shell.selftest", "16/16"), ("glide_bento.selftest", "16/16")):
            rc, out = py(f"import runpy; runpy.run_module({modul!r}, run_name='__main__')", src)
            if not TK:
                continue  # Linux-Grundstufe ohne Anzeige: Tk-Selbsttests laufen in der Vollprüfung
            assert rc == 0 and erwartet in out, (modul, out[-1200:])

        # 3. Herabstufung
        rc, out = lauf("--commit", ALT, str(src))
        assert rc == 2 and "Herabstufung" in out, out

        # 4. fehlende und manipulierte Dateien
        (src / "glide_shell/motion.py").unlink()
        with open(src / "glide_shell/text_fit.py", "a", encoding="utf-8") as datei:
            datei.write("\n# lokal\n")
        rc, out = lauf("--pruefen", "--mit-bento", str(src))
        assert rc == 1 and "motion.py: fehlt" in out and "text_fit.py: verändert" in out, out

        # 5. Rückkehr; zuerst eine manipulierte Sicherung
        kaputt = tmp / "kaputt"
        shutil.copytree(sicherung, kaputt)
        with open(kaputt / "glide_shell/compat.py" if (kaputt / "glide_shell/compat.py").exists()
                  else kaputt / "glide_shell/motion.py", "a", encoding="utf-8") as datei:
            datei.write("\n# manipuliert\n")
        vorher = hashes(src / "glide_shell")
        rc, out = lauf("--zurueck", str(kaputt), str(src))
        assert rc == 2 and "beschädigt" in out and hashes(src / "glide_shell") == vorher, out
        bento_ordner = src / "glide_bento"
        lokal = bento_ordner / "lokale_notiz.txt"
        lokal.write_text("Fremde Datei", encoding="utf-8")
        rc, out = lauf("--zurueck", str(sicherung), str(src))
        assert rc == 2 and "fremde Dateien" in out and hashes(src / "glide_shell") == vorher, out
        assert lokal.read_text(encoding="utf-8") == "Fremde Datei"
        lokal.unlink()
        rc, out = lauf("--zurueck", str(sicherung), str(src))
        assert rc == 0 and "glide_bento entfernt" in out, out
        assert not bento_ordner.exists(), "Rückkehr darf kein inkompatibles Bento hinterlassen"
        assert hashes(src / "glide_shell") == stand_062, "Rückkehr nicht bytegenau"
        assert {k: v for k, v in hashes(src.parent).items() if not k.startswith("src/glide_")} == fach_vorher
        rc, out = py("import glide_shell; print(glide_shell.SHELL_VERSION)", src)
        assert rc == 0 and out.strip() == "0.6.2", out
    print(f"test_framework_aktualisierung: OK – 0.6.2 ({ALT}) -> {glide_shell.SHELL_VERSION} mit Sicherung, "
          "Host-Vertrag, Herabstufung, fehlende/manipulierte Dateien, Rückkehr bytegenau, Bento-Kompatibilität"
          + ("" if TK else " (ohne Anzeige: Tk-Selbsttests übersprungen)"))


def tk_verfuegbar():
    e = subprocess.run([sys.executable, "-B", "-c", "import tkinter; tkinter.Tk().destroy()"],
                       capture_output=True, text=True, timeout=60)
    return e.returncode == 0


class Aktualisierung(unittest.TestCase):
    """Läuft auch über `unittest discover` (Werkzeugtests der CI-Grundstufe)."""

    def test_aktualisierung_062_auf_aktuell(self):
        global TK
        if subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", ALT + "^{commit}"],
                          capture_output=True).returncode != 0:
            self.skipTest(f"Commit {ALT} nicht verfügbar (flacher Klon)")
        TK = tk_verfuegbar()
        haupt()

    def test_rekursiver_host_vertrag_erkennt_verschachteltes_modul(self):
        with tempfile.TemporaryDirectory() as boden:
            tmp = Path(boden)
            src = tmp / "src"
            (src / "app" / "ui").mkdir(parents=True)
            (src / "app" / "ui" / "broken.py").write_text(
                "from glide_shell.compat import nicht_existent_name\n", encoding="utf-8"
            )
            rc, out = lauf("--pruefen", str(src))
            self.assertEqual(rc, 1, out)
            self.assertIn("Host-Vertrag", out)
            self.assertIn("nicht_existent_name", out)
            rc2, out2 = lauf("--unsauber-erlauben", str(src))
            self.assertEqual(rc2, 2, out2)
            self.assertFalse((src / "glide_shell").exists())

    def test_dateien_ohne_host_code_lassen_sich_ausnehmen(self):
        with tempfile.TemporaryDirectory() as boden:
            src = Path(boden) / "src"
            (src / "research").mkdir(parents=True)
            (src / "research" / "messung.py").write_bytes(b"\x00\x01 keine Quelle")
            (src / "app.py").write_text("from glide_shell.compat import nicht_existent_name\n", encoding="utf-8")
            rc, out = lauf("--pruefen", str(src))
            self.assertEqual(rc, 1, out)
            self.assertIn("--host-auslassen", out)
            rc, out = lauf("--pruefen", "--host-auslassen", "research", str(src))
            self.assertNotIn("messung.py", out)
            self.assertIn("nicht_existent_name", out, "der übrige Host bleibt geprüft")
            (src / "app.py").unlink()
            rc, out = lauf("--unsauber-erlauben", "--host-auslassen", "research", str(src))
            self.assertEqual(rc, 0, out)

    def test_kombinierter_bento_fehler_rollt_shell_atomar_zurueck(self):
        if subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", ALT + "^{commit}"],
                          capture_output=True).returncode != 0:
            self.skipTest(f"Commit {ALT} nicht verfügbar (flacher Klon)")
        for mit_sicherung in (True, False):
            with self.subTest(mit_sicherung=mit_sicherung), tempfile.TemporaryDirectory() as boden:
                tmp = Path(boden)
                src = tmp / "src"
                src.mkdir()
                rc, out = lauf("--commit", ALT, str(src))
                self.assertEqual(rc, 0, out)
                stand_062 = hashes(src / "glide_shell")
                # Fremde Datei in glide_bento provoziert einen Fehler nach der Shell-Übernahme
                bento_dir = src / "glide_bento"
                bento_dir.mkdir()
                fremd = bento_dir / "eigene_datei.py"
                fremd.write_text("# host bento conflict\n", encoding="utf-8")
                args = ["--mit-bento", "--unsauber-erlauben"]
                if mit_sicherung:
                    args += ["--sicherung", str(tmp / "sich")]
                args.append(str(src))
                rc, out = lauf(*args)
                self.assertNotEqual(rc, 0, out)
                self.assertIn("Rollback:", out)
                self.assertEqual(hashes(src / "glide_shell"), stand_062, out)
                self.assertTrue(fremd.is_file(), out)


CHECKPOINT_WERKZEUG = REPO / "scripts/pflege/framework_checkpoint.py"
# Dokumentierte Version-1-Kennungen (Windows-Sortierung) und die plattformgleichen Version-2-Kennungen derselben Bytes.
HISTORISCHE_CHECKPOINTS = (
    ("93bd1124a8d5e275edbe3d09365154b9ce327049",
     "75ec9e4f27811ea072702c1a6ab42e32e9a7034efb8abd27092593723a1f4c27",   # E07 (E07A/E07B)
     "6832d61d1204ce58bd8d5bfcc954e038bcdedf09facf676cbeca80de9fbce51b"),
    ("e950875776234c7409f163f8f2fc3cb3c16b4d8c",
     "8a63d166a5f9ce85b0a3394bc3e3d6f26955fbfc8926abd47070bb8849c86895",   # STEPS / Chess & Chains (SHELL_MANIFEST)
     "66dd7152446d9db49550c30d5809c893b1c54ebacd4cdbe854c2a5364a5e081c"),
)


def checkpoint_modul():
    import importlib.util
    spec = importlib.util.spec_from_file_location("framework_checkpoint_test", CHECKPOINT_WERKZEUG)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


def checkpoint_lauf(*args):
    e = subprocess.run([sys.executable, "-X", "utf8", "-B", str(CHECKPOINT_WERKZEUG), *args],
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    return e.returncode, (e.stdout or "") + (e.stderr or "")


class WindowsSortierung(type(Path())):
    """Pfad, der sich beim Sortieren wie `pathlib.WindowsPath` verhält (Pfadteile ohne Groß-/Kleinschreibung)."""

    def _windows_schluessel(self):
        return [teil.lower() for teil in self.parts]

    def __lt__(self, other):
        return self._windows_schluessel() < other._windows_schluessel()

    def __gt__(self, other):
        return self._windows_schluessel() > other._windows_schluessel()


def als_version_1(ordner, reihenfolge):
    """Formt einen Version-2-Checkpoint in die Ablage eines historischen Version-1-Laufs um."""
    modul = checkpoint_modul()
    datei = Path(ordner) / "CHECKPOINT.json"
    daten = json.loads(datei.read_text(encoding="utf-8"))
    daten.pop("manifest_order", None)
    daten["version"] = 1
    schluessel = modul.ALT_REIHENFOLGEN[reihenfolge]
    daten["files"] = sorted(daten["files"], key=lambda e: (schluessel(e["path"]), e["path"]))
    daten["snapshot_id"] = modul.kennung(daten["source_commit"], daten["local_changes_sha256"], daten["files"])
    datei.write_text(json.dumps(daten, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return daten


class CheckpointReihenfolge(unittest.TestCase):
    """Plattformgleiche Snapshot-Kennungen (Format 2) und weiter prüfbare Altkennungen (Format 1)."""

    def commit_oder_skip(self, commit):
        if subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", commit + "^{commit}"],
                          capture_output=True).returncode != 0:
            self.skipTest(f"Commit {commit[:8]} nicht verfügbar (flacher Klon)")

    def test_manifest_haengt_nicht_von_der_pfadsortierung_des_systems_ab(self):
        modul = checkpoint_modul()
        namen = ("README.md", "__init__.py", "card.py", "Zeta/x.txt", "a-b/x", "a/b", "b.TXT", "B_klein.md", "Ärger.txt")
        with tempfile.TemporaryDirectory() as boden:
            ordner = Path(boden)
            for name in namen:
                (ordner / name).parent.mkdir(parents=True, exist_ok=True)
                (ordner / name).write_text(name, encoding="utf-8")
            posix = modul.manifest(ordner)
            windows = modul.manifest(WindowsSortierung(ordner))
        self.assertEqual([e["path"] for e in posix], sorted(namen))
        self.assertEqual(posix, windows)
        self.assertEqual(modul.kennung("c", "a", posix), modul.kennung("c", "a", windows))

    def test_neue_kennung_ist_plattformgleich_und_altkennung_bleibt_pruefbar(self):
        for commit, alt_kennung, neue_kennung in HISTORISCHE_CHECKPOINTS:
            with self.subTest(commit=commit[:8]):
                self.commit_oder_skip(commit)
                with tempfile.TemporaryDirectory(prefix="glide-ckr-") as boden:
                    ziel = Path(boden) / "c"
                    rc, out = checkpoint_lauf("--commit", commit, str(ziel))
                    self.assertEqual(rc, 0, out)
                    daten = json.loads((ziel / "CHECKPOINT.json").read_text(encoding="utf-8"))
                    self.assertEqual((daten["version"], daten["manifest_order"]), (2, "posix-path-codepoint"))
                    self.assertEqual([e["path"] for e in daten["files"]], sorted(e["path"] for e in daten["files"]))
                    self.assertIsNone(daten.get("qa_interface"))
                    self.assertEqual(daten.get("tools"), ["tools/shell_uebernehmen.py", "tools/framework_checkpoint.py"])
                    # Auf jedem System dieselbe neue Kennung für dieselben Bytes.
                    self.assertEqual(daten["snapshot_id"], neue_kennung)
                    rc, out = checkpoint_lauf("--pruefen", str(ziel))
                    self.assertEqual(rc, 0, out)
                    self.assertIn("posix-path-codepoint · unverändert", out)
                    # Historischer Windows-Lauf: dokumentierte Kennung, auf jedem System prüfbar.
                    alt = als_version_1(ziel, "windows-path-casefold")
                    self.assertEqual(alt["snapshot_id"], alt_kennung)
                    rc, out = checkpoint_lauf("--pruefen", str(ziel))
                    self.assertEqual(rc, 0, out)
                    self.assertIn(f"Checkpoint {alt_kennung[:16]}", out)
                    self.assertIn("windows-path-casefold (Altkennung) · unverändert", out)
                    # Historischer POSIX-Lauf (Linux/macOS) bleibt ebenfalls prüfbar.
                    als_version_1(ziel, "posix-path-parts")
                    rc, out = checkpoint_lauf("--pruefen", str(ziel))
                    self.assertEqual(rc, 0, out)

    def test_format_und_reihenfolge_sind_verbindlich(self):
        modul = checkpoint_modul()
        with tempfile.TemporaryDirectory() as boden:
            ziel = Path(boden)
            manifest = ziel / "CHECKPOINT.json"
            (ziel / "probe.txt").write_text("Probe", encoding="utf-8")
            dateien = modul.manifest(ziel)
            signatur = modul.kennung("commit", "", dateien)
            basis = dict(version=2, manifest_order="posix-path-codepoint",
                         source_commit="commit", local_changes_sha256="",
                         files=dateien, snapshot_id=signatur)
            varianten = [dict(basis, version=999), dict(basis, version=True),
                         dict(basis, version=1), dict(basis, manifest_order="windows-path-casefold"),
                         {key: value for key, value in basis.items() if key != "manifest_order"}]
            manifest.write_text(json.dumps(basis), encoding="utf-8")
            self.assertEqual(modul.pruefen(ziel)[1], [])
            for daten in varianten:
                with self.subTest(daten=daten):
                    manifest.write_text(json.dumps(daten), encoding="utf-8")
                    self.assertTrue(modul.pruefen(ziel)[1])

    def test_version_1_mit_fremder_reihenfolge_oder_veraenderter_datei_wird_abgewiesen(self):
        commit = HISTORISCHE_CHECKPOINTS[0][0]
        self.commit_oder_skip(commit)
        with tempfile.TemporaryDirectory(prefix="glide-ckr-") as boden:
            ziel = Path(boden) / "c"
            rc, out = checkpoint_lauf("--commit", commit, str(ziel))
            self.assertEqual(rc, 0, out)
            daten = als_version_1(ziel, "windows-path-casefold")
            datei = ziel / "CHECKPOINT.json"
            # Keine der historischen Reihenfolgen: Kennung neu über die Fremdreihenfolge, trotzdem abgewiesen.
            fremd = dict(daten, files=list(reversed(daten["files"])))
            modul = checkpoint_modul()
            fremd["snapshot_id"] = modul.kennung(fremd["source_commit"], fremd["local_changes_sha256"], fremd["files"])
            datei.write_text(json.dumps(fremd), encoding="utf-8")
            rc, out = checkpoint_lauf("--pruefen", str(ziel))
            self.assertEqual(rc, 1, out)
            self.assertIn("abweichende Reihenfolge", out)
            # Unbekannte Reihenfolge in Format 2.
            datei.write_text(json.dumps(dict(daten, version=2, manifest_order="lokal")), encoding="utf-8")
            rc, out = checkpoint_lauf("--pruefen", str(ziel))
            self.assertEqual(rc, 1, out)
            self.assertIn("unbekannte Manifestreihenfolge", out)
            # Altkennung mit veränderter Datei.
            datei.write_text(json.dumps(daten), encoding="utf-8")
            with open(ziel / "src/glide_shell/motion.py", "a", encoding="utf-8") as handle:
                handle.write("\n# verändert\n")
            rc, out = checkpoint_lauf("--pruefen", str(ziel))
            self.assertEqual(rc, 1, out)
            self.assertIn("src/glide_shell/motion.py", out)
            self.assertIn("Snapshot-Kennung stimmt nicht", out)

    def test_qa_modul_ist_ab_shell_0_27_0_pflicht_und_historische_staende_reproduzierbar(self):
        modul = checkpoint_modul()
        commit_ohne_qa = "05af1e82e6ad32e49e02202ed291037e7ef1a60d"
        if subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", commit_ohne_qa + "^{commit}"],
                          capture_output=True).returncode == 0:
            self.assertIsNone(modul._qa_werkzeug_fuer_stand(commit_ohne_qa, False, "0.26.0"))
            with self.assertRaises(SystemExit) as ctx:
                modul._qa_werkzeug_fuer_stand(commit_ohne_qa, False, "0.27.0")
            self.assertIn("scripts/qa/glide_layout_qa.py", str(ctx.exception))

        # Historischer Stand MIT QA-Modul (d5694c40, Shell 0.25.0) reproduziert exakt 64fd8fe2...
        c_mit_qa = "d5694c4088221363c9cce4797fe24eb50e9b84c9"
        c_doku_only = "4ca397f7fe01bfda5a9c89f3aabb90c136af3797"
        if (subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", c_mit_qa + "^{commit}"], capture_output=True).returncode == 0
                and subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "--quiet", c_doku_only + "^{commit}"], capture_output=True).returncode == 0):
            with tempfile.TemporaryDirectory(prefix="glide-ck-hist-qa-") as boden:
                z1 = Path(boden) / "c1"
                z2 = Path(boden) / "c2"
                rc1, out1 = checkpoint_lauf("--commit", c_mit_qa, str(z1))
                self.assertEqual(rc1, 0, out1)
                rc2, out2 = checkpoint_lauf("--commit", c_doku_only, str(z2))
                self.assertEqual(rc2, 0, out2)
                d1 = json.loads((z1 / "CHECKPOINT.json").read_text(encoding="utf-8"))
                d2 = json.loads((z2 / "CHECKPOINT.json").read_text(encoding="utf-8"))
                self.assertEqual(d1["snapshot_id"], "64fd8fe2c2d73ee5230e69a4f2e9a1de76acdff4ff6a4b8aeff5b7a63ee41681")
                self.assertEqual((d1["qa_interface"] or {}).get("version"), "1.0.0")
                runtime_d1 = [e for e in d1["files"] if not e["path"].endswith("MANIFEST.json")]
                runtime_d2 = [e for e in d2["files"] if not e["path"].endswith("MANIFEST.json")]
                self.assertEqual(runtime_d1, runtime_d2)
                self.assertNotEqual(d1["snapshot_id"], d2["snapshot_id"])


TK = True


if __name__ == "__main__":
    unittest.main()
