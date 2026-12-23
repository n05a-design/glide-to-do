# SPDX-License-Identifier: MPL-2.0
"""Regressionen für das Werkzeug zur Bauabhängigkeits- und Lizenzprüfung (ohne Netzwerk)."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/pflege/pruefe_bauabhaengigkeiten.py"
spec = importlib.util.spec_from_file_location("pruefe_bau", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)

HASH_A, HASH_B = "a" * 64, "b" * 64


def requirement(name, version, *hashes):
    return f"{name}=={version} \\\n" + " \\\n".join(f"    --hash=sha256:{h}" for h in hashes) + "\n"


class ToolTests(unittest.TestCase):
    def test_repository_state_is_consistent(self):
        self.assertEqual(tool.problems(), [])

    def test_requirements_without_hash_or_pinning_are_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "build-x.txt"
            path.write_text("--require-hashes\npypdf==1.0\nsetuptools>=1\n", encoding="utf-8")
            _, issues = tool.parse_requirements(path)
            self.assertTrue(any("ohne Hash" in i for i in issues))
            self.assertTrue(any("nicht gebundene" in i for i in issues))
            path.write_text(requirement("pypdf", "1.0", HASH_A), encoding="utf-8")
            self.assertTrue(any("--require-hashes" in i for i in tool.parse_requirements(path)[1]))
            path.write_text("--require-hashes\n" + requirement("pypdf", "1.0", "xyz"), encoding="utf-8")
            self.assertTrue(any("ungültiger Hash" in i for i in tool.parse_requirements(path)[1]))

    def test_dependabot_state_is_red_until_manifest_is_synchronised(self):
        original = (tool.REQUIREMENTS, tool.MANIFEST)
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            try:
                mac = (ROOT / "requirements/build-macos.txt").read_text(encoding="utf-8")
                win = (ROOT / "requirements/build-windows.txt").read_text(encoding="utf-8")
                version = tool.parse_requirements(ROOT / "requirements/build-macos.txt")[0]["pypdf"][0]
                (folder / "build-macos.txt").write_text(mac.replace(f"pypdf=={version}", "pypdf==99.0.0"), encoding="utf-8")
                (folder / "build-windows.txt").write_text(win, encoding="utf-8")
                tool.REQUIREMENTS = {"macos": folder / "build-macos.txt", "windows": folder / "build-windows.txt"}
                found = tool.problems()
                self.assertTrue(any("pypdf: Manifest" in i for i in found), found)
                self.assertTrue(any("zwischen macOS und Windows" in i for i in found), found)
            finally:
                tool.REQUIREMENTS, tool.MANIFEST = original

    def test_artifact_check_is_read_only_and_reports_transactional_plan(self):
        with Synthetic() as world:
            before = world.snapshot()
            plan, errors, updates = tool_in(world, tool.check_artifacts, tool.mirror_fetch(world.mirror))
            self.assertEqual(errors, [])
            self.assertEqual(sorted(updates), ["pkga", "pkgb"])
            self.assertEqual(world.snapshot(), before, "Die Prüfung darf keine Datei ändern")

    def test_write_manifest_is_atomic_and_changes_only_version_and_source(self):
        with Synthetic() as world:
            tool.set_root(world.root)
            try:
                self.assertTrue(tool.write_manifest({"pkga": ("2.0", "https://pypi.org/project/pkga/2.0/")}))
                document = json.loads(tool.MANIFEST.read_text())
                self.assertEqual([c["version"] for c in document["components"]], ["2.0", "1.0"])
                self.assertEqual(document["components"][0]["files"], world.manifest()["components"][0]["files"])
                self.assertFalse(tool.write_manifest({"pkga": ("2.0", "https://pypi.org/project/pkga/2.0/")}), "idempotent")
                self.assertEqual([p.name for p in tool.MANIFEST.parent.glob(".manifest-*")], [])
            finally:
                tool.set_root(ROOT)


class CommandLineTests(unittest.TestCase):
    """Echte Aufrufe der Befehlszeile gegen synthetische Bestände (kein Netzwerk, keine echten Dateien)."""

    def run_cli(self, world, *arguments):
        return subprocess.run([sys.executable, "-B", str(SCRIPT), "--wurzel", str(world.root), "--spiegel", str(world.mirror),
                               *arguments], capture_output=True, text=True, timeout=60)

    def test_A_dependabot_state_is_red_in_check_mode_and_changes_nothing(self):
        with Synthetic() as world:
            before = world.snapshot()
            result = self.run_cli(world)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("Manifest 1.0 ≠ Pin 2.0", result.stderr)
            result = self.run_cli(world, "--artefakte")
            self.assertEqual(result.returncode, 1, "Prüfmodus mit Artefakten meldet den Befund weiterhin")
            self.assertEqual(world.snapshot(), before)

    def test_B_C_F_sync_writes_manifest_ends_green_and_is_idempotent(self):
        with Synthetic() as world:
            result = self.run_cli(world, "--artefakte", "--schreiben")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn("FEHLER", result.stderr, "Behobene Vorbefunde dürfen den Endzustand nicht färben")
            manifest = world.manifest()
            self.assertEqual([(c["version"], c["source"]) for c in manifest["components"]],
                             [("2.0", "https://pypi.org/project/pkga/2.0/"), ("2.0", "https://pypi.org/project/pkgb/2.0/")])
            self.assertEqual(self.run_cli(world).returncode, 0, "Offline-Prüfung des Endzustands")
            after = world.snapshot()
            again = self.run_cli(world, "--artefakte", "--schreiben")
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertEqual(world.snapshot(), after, "Wiederholter Lauf ändert nichts")

    def test_D_failure_in_a_later_package_causes_no_partial_update(self):
        with Synthetic(changed_license="pkgb") as world:
            before = world.snapshot()
            result = self.run_cli(world, "--artefakte", "--schreiben")
            self.assertEqual(result.returncode, 1)
            self.assertIn("pkgb==2.0", result.stderr)
            self.assertEqual(world.snapshot(), before, "pkga darf nicht allein nachgeführt werden")

    def test_E_tampered_checksum_license_and_new_license_file_are_rejected(self):
        for scenario, message in (("wrong_pin_hash", "Hashes im Pin weichen"), ("tampered_wheel", "passt nicht zum gepinnten Hash"),
                                  ("changed_license", "Lizenzbeleg"), ("new_license_file", "neue oder geänderte Lizenzdatei"),
                                  ("missing_file", "Prüfung nicht möglich")):
            with self.subTest(scenario), Synthetic(**{scenario: "pkga" if scenario != "changed_license" else "pkga"}) as world:
                before = world.snapshot()
                result = self.run_cli(world, "--artefakte", "--schreiben")
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(message, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(world.snapshot(), before)

    def test_write_without_artifacts_is_rejected(self):
        with Synthetic() as world:
            result = self.run_cli(world, "--schreiben")
            self.assertEqual(result.returncode, 2)
            self.assertIn("--artefakte", result.stderr)

    def test_diverging_shared_pin_is_detected(self):
        with Synthetic(windows_pin="1.5") as world:
            result = self.run_cli(world)
            self.assertEqual(result.returncode, 1)
            self.assertIn("zwischen macOS und Windows", result.stderr)

    def test_manipulated_license_on_disk_and_unpinned_line_are_detected(self):
        with Synthetic(manifest_ok=True) as world:
            self.assertEqual(self.run_cli(world).returncode, 0, "konsistenter Ausgangsbestand")
            (world.manifest_dir / "pkga-LICENSE").write_bytes(b"veraendert\n")
            self.assertEqual(self.run_cli(world).returncode, 1)


class Synthetic:
    """Kleiner Glide-Baum mit zwei Bauabhängigkeiten, Manifest 1.0 und Dependabot-Pins 2.0 samt lokalem PyPI-Spiegel."""

    LICENSE = b"Lizenz\n"

    def __init__(self, changed_license=None, wrong_pin_hash=None, tampered_wheel=None, new_license_file=None,
                 missing_file=None, windows_pin="2.0", manifest_ok=False):
        self.options = dict(changed_license=changed_license, wrong_pin_hash=wrong_pin_hash, tampered_wheel=tampered_wheel,
                            new_license_file=new_license_file, missing_file=missing_file)
        self.windows_pin, self.manifest_ok = windows_pin, manifest_ok

    def wheel(self, name, version, license_bytes, extra=None):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr(f"{name}-{version}.dist-info/licenses/LICENSE", license_bytes)
            if extra:
                archive.writestr(f"{name}-{version}.dist-info/licenses/NOTICE", extra)
        return buffer.getvalue()

    def __enter__(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name)
        self.root, self.mirror = base / "glide", base / "pypi"
        self.manifest_dir = self.root / "packaging/paket/lizenzen/macos"
        for folder in (self.root / "requirements", self.manifest_dir, self.mirror / "files"):
            folder.mkdir(parents=True)
        paket = self.root / "packaging/paket"
        (paket / "lizenzen_vorbereiten_macos.py").write_text("BUILD = {'pkga': 'pkga', 'pkgb': 'pkgb'}\n", encoding="utf-8")
        (paket / "lizenzen_vorbereiten_windows.py").write_text('BUILD = ("pkga", "pkgb")\n', encoding="utf-8")
        components, mac, win = [], ["--require-hashes"], ["--require-hashes"]
        for name in ("pkga", "pkgb"):
            version = "1.0" if not self.manifest_ok else "2.0"
            for release in ("1.0", "2.0"):
                license_bytes = self.LICENSE
                extra = None
                if release == "2.0" and self.options["changed_license"] == name:
                    license_bytes = b"Neue Bedingungen\n"
                if release == "2.0" and self.options["new_license_file"] == name:
                    extra = b"Neue Hinweise\n"
                data = self.wheel(name, release, license_bytes, extra)
                digest = hashlib.sha256(data).hexdigest()
                filename = f"{name}-{release}-py3-none-any.whl"
                served = b"anderer Inhalt" if release == "2.0" and self.options["tampered_wheel"] == name else data
                if not (release == "2.0" and self.options["missing_file"] == name):
                    (self.mirror / "files" / filename).write_bytes(served)
                listed = digest if not (release == "2.0" and self.options["wrong_pin_hash"] == name) else "f" * 64
                meta = {"urls": [{"filename": filename, "url": "https://files/" + filename, "digests": {"sha256": listed}}]}
                target = self.mirror / "pypi" / name / release
                target.mkdir(parents=True)
                (target / "json").write_text(json.dumps(meta), encoding="utf-8")
                if release == "2.0":
                    pin_hash = digest
                    line = f"{name}==2.0 \\\n    --hash=sha256:{pin_hash}\n"
                    mac.append(line)
                    win.append(line.replace("==2.0", "==" + (self.windows_pin if name == "pkga" else "2.0")))
            (self.manifest_dir / f"{name}-LICENSE").write_bytes(self.LICENSE)
            components.append({"name": name, "version": version, "source": f"https://pypi.org/project/{name}/{version}/",
                               "files": {f"{name}-LICENSE": hashlib.sha256(self.LICENSE).hexdigest()}})
        (self.root / "requirements/build-macos.txt").write_text("\n".join(mac), encoding="utf-8")
        (self.root / "requirements/build-windows.txt").write_text("\n".join(win), encoding="utf-8")
        (self.manifest_dir / "manifest.json").write_text(json.dumps({"components": components}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return self

    def __exit__(self, *exc):
        self.temp.cleanup()

    def manifest(self):
        return json.loads((self.manifest_dir / "manifest.json").read_text(encoding="utf-8"))

    def snapshot(self):
        return {str(p.relative_to(self.root)): p.read_bytes() for p in sorted(self.root.rglob("*")) if p.is_file()}


def tool_in(world, function, *arguments):
    tool.set_root(world.root)
    try:
        return function(*arguments)
    finally:
        tool.set_root(ROOT)


if __name__ == "__main__":
    unittest.main()
