# SPDX-License-Identifier: MPL-2.0
"""Regressionen für das Werkzeug zur Bauabhängigkeits- und Lizenzprüfung (ohne Netzwerk)."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("pruefe_bau", ROOT / "scripts/pflege/pruefe_bauabhaengigkeiten.py")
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

    def test_artifact_check_detects_hash_drift_tampered_license_and_updates_only_manifest_version(self):
        licence = b"Original license text\n"
        wheel = io.BytesIO()
        with zipfile.ZipFile(wheel, "w") as archive:
            archive.writestr("pypdf-9.0.dist-info/licenses/LICENSE", licence)
        wheel_bytes = wheel.getvalue()
        wheel_hash = hashlib.sha256(wheel_bytes).hexdigest()

        def fetch_for(official_hashes, wheel_payload):
            def fetch(url):
                if url.endswith("/json"):
                    return json.dumps({"urls": [{"filename": "pypdf-9.0-py3-none-any.whl", "url": "https://files/pypdf.whl",
                                                 "digests": {"sha256": h}} for h in official_hashes]}).encode()
                return wheel_payload
            return fetch

        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            (folder / "pypdf-LICENSE.txt").write_bytes(licence)
            manifest = {"components": [{"name": "pypdf", "version": "8.0", "source": "https://pypi.org/project/pypdf/8.0/",
                                        "files": {"pypdf-LICENSE.txt": hashlib.sha256(licence).hexdigest()}}]}
            (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            (folder / "build-macos.txt").write_text("--require-hashes\n" + requirement("pypdf", "9.0", wheel_hash), encoding="utf-8")
            original = (tool.REQUIREMENTS, tool.MANIFEST)
            tool.REQUIREMENTS, tool.MANIFEST = {"macos": folder / "build-macos.txt"}, folder / "manifest.json"
            try:
                plan, errors = tool.check_artifacts(fetch=fetch_for([wheel_hash], wheel_bytes))
                self.assertEqual(errors, [])
                self.assertIn("byteidentisch", plan[0][3])
                self.assertEqual(json.loads(tool.MANIFEST.read_text())["components"][0]["version"], "8.0", "ohne --schreiben nichts ändern")
                tool.check_artifacts(write=True, fetch=fetch_for([wheel_hash], wheel_bytes))
                entry = json.loads(tool.MANIFEST.read_text())["components"][0]
                self.assertEqual((entry["version"], entry["source"]), ("9.0", "https://pypi.org/project/pypdf/9.0/"))
                self.assertEqual(entry["files"], manifest["components"][0]["files"])
                _, errors = tool.check_artifacts(fetch=fetch_for([wheel_hash, HASH_B], wheel_bytes))
                self.assertTrue(any("Hashes im Pin weichen" in e for e in errors), errors)
                _, errors = tool.check_artifacts(fetch=fetch_for([wheel_hash], b"anderer Inhalt"))
                self.assertTrue(any("Wheel passt nicht" in e for e in errors), errors)
                tampered = io.BytesIO()
                with zipfile.ZipFile(tampered, "w") as archive:
                    archive.writestr("pypdf-9.0.dist-info/licenses/LICENSE", b"Veraendert\n")
                tampered_hash = hashlib.sha256(tampered.getvalue()).hexdigest()
                (folder / "build-macos.txt").write_text("--require-hashes\n" + requirement("pypdf", "9.0", tampered_hash), encoding="utf-8")
                plan, errors = tool.check_artifacts(write=True, fetch=fetch_for([tampered_hash], tampered.getvalue()))
                self.assertTrue(any("Lizenzbeleg weicht" in e for e in errors), errors)
                self.assertEqual(json.loads(tool.MANIFEST.read_text())["components"][0]["files"], manifest["components"][0]["files"])
            finally:
                tool.REQUIREMENTS, tool.MANIFEST = original


if __name__ == "__main__":
    unittest.main()
