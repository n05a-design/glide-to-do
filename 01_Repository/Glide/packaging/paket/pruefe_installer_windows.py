# SPDX-License-Identifier: MPL-2.0
"""Installationsprobe des Windows-Installers auf einem vergänglichen Hosted-CI-Runner.

Ablauf: veröffentlichten Vorgänger (feste SHA-256) still installieren, künstliche
Benutzerdaten anlegen, den neuen Installer darüber ausführen, Dateien, Version,
Startmenü und Selbsttest der installierten Anwendung prüfen, deinstallieren.
Die Benutzerdaten müssen über alle Schritte bytegleich bleiben. Außerhalb von
GitHub Actions verweigert die Probe den Start, damit keine echte Installation
und kein echter Datenordner angefasst wird.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

VORGAENGER = "1.4.1"
VORGAENGER_URL = ("https://github.com/n05a-design/glide-to-do/releases/download/v1.4.1/"
                  "Glide-1.4.1-windows-x64-setup.exe")
VORGAENGER_SHA256 = "5e3e0befaf495d367cffb0e23f83565b54a9b6f2f6a308caf287764e19d07063"
# `AppId={{GUID}}` in glide_setup.iss ergibt in Inno Setup eine doppelte schließende
# Klammer. Der Schlüssel darf sich nicht ändern, sonst erkennt ein Update den Vorgänger nicht.
APP_ID = "{0A756FC5-5DDB-4B0F-9EC8-B4AA85753597}}_is1"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(Path(root).rglob("*")) if p.is_file()}


def installed_version():
    import winreg
    key = r"Software\Microsoft\Windows\CurrentVersion\Uninstall" + "\\" + APP_ID
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key) as handle:
            return winreg.QueryValueEx(handle, "DisplayVersion")[0]
    except OSError:
        return None


def run(command, **kwargs):
    return subprocess.run([str(c) for c in command], timeout=600, **kwargs).returncode


def check(result, name, ok, detail=""):
    result["schritte"].append({"schritt": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("OK    " if ok else "FEHLER"), name, detail if not ok else "")
    return bool(ok)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--installer", type=Path, required=True)
    parser.add_argument("--paket", type=Path, required=True, help="Gebauter Paketordner (dist/Glide)")
    parser.add_argument("--version", required=True)
    parser.add_argument("--bericht", type=Path, required=True)
    args = parser.parse_args(argv)
    if sys.platform != "win32" or os.environ.get("GITHUB_ACTIONS") != "true" or not os.environ.get("RUNNER_TEMP"):
        parser.error("Nur auf einem Windows-Runner von GitHub Actions")
    work = Path(os.environ["RUNNER_TEMP"]) / "installerprobe"
    work.mkdir(parents=True, exist_ok=False)
    target = Path(os.environ["LOCALAPPDATA"]) / "Programs" / "Glide"
    data = Path(os.environ["APPDATA"]) / "Glide"
    shortcut = Path(os.environ["APPDATA"]) / "Microsoft/Windows/Start Menu/Programs/Glide.lnk"
    result = {"vorgaenger": VORGAENGER, "version": args.version, "schritte": []}
    silent = ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CURRENTUSER"]
    ok = True
    try:
        ok &= check(result, "Ausgangszustand ohne Installation und Daten", not target.exists() and not data.exists())
        previous = work / "vorgaenger-setup.exe"
        with urllib.request.urlopen(VORGAENGER_URL, timeout=120) as response:
            previous.write_bytes(response.read())
        if not check(result, "Vorgänger-Installer mit fester Prüfsumme", sha(previous) == VORGAENGER_SHA256):
            raise SystemExit(1)
        ok &= check(result, "Installation des Vorgängers", run([previous, *silent]) == 0 and installed_version() == VORGAENGER,
                    installed_version())
        (data / "attachments").mkdir(parents=True)
        (data / "liste_speicher.json").write_text('{"synthetisch": "Installationsprobe"}\n', encoding="utf-8")
        (data / "settings.json").write_text('{"synthetisch": true}\n', encoding="utf-8")
        (data / "attachments" / "probe.bin").write_bytes(bytes(range(256)))
        before = tree(data)
        ok &= check(result, "Update über den Vorgänger", run([args.installer, *silent]) == 0)
        ok &= check(result, "Version im Deinstallationseintrag", installed_version() == args.version, installed_version())
        installed, built = tree(target), tree(args.paket)
        wrong = sorted(k for k, v in built.items() if installed.get(k) != v)
        ok &= check(result, "Installierte Dateien entsprechen dem Paket", not wrong, wrong[:5])
        ok &= check(result, "Startmenüeintrag", shortcut.is_file(), shortcut)
        report = work / "selbsttest.json"
        system = Path(os.environ["SYSTEMROOT"]) / "System32"
        environment = {k: v for k, v in os.environ.items()
                       if k.upper() not in ("PATH", "PYTHONHOME", "PYTHONPATH", "TCL_LIBRARY", "TK_LIBRARY")}
        environment["PATH"] = str(system)
        code = run([target / "Glide.exe", "--paket-pruefen", report], env=environment, cwd=work)
        smoke = json.loads(report.read_text(encoding="utf-8")) if report.is_file() else {}
        result["selbsttest"] = smoke
        ok &= check(result, "Selbsttest der installierten Anwendung", code == 0 and smoke.get("exitcode") == 0
                    and smoke.get("app_version") == args.version, code)
        ok &= check(result, "Benutzerdaten nach Update und Start unverändert", tree(data) == before)
        uninstaller = target / "unins000.exe"
        code = run([uninstaller, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"])
        for _ in range(60):  # Der Deinstaller räumt in einem Folgeprozess auf.
            if not (target / "Glide.exe").exists() and not uninstaller.exists():
                break
            time.sleep(1)
        ok &= check(result, "Deinstallation entfernt Anwendung, Eintrag und Startmenü",
                    code == 0 and not (target / "Glide.exe").exists() and installed_version() is None
                    and not shortcut.exists(), code)
        ok &= check(result, "Benutzerdaten nach Deinstallation unverändert", tree(data) == before)
    except Exception as error:  # Befund statt Absturz ohne Bericht
        ok = check(result, "Probe abgebrochen", False, f"{type(error).__name__}: {error}")
    finally:
        result["exitcode"] = 0 if ok else 1
        args.bericht.parent.mkdir(parents=True, exist_ok=True)
        args.bericht.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result["exitcode"]


if __name__ == "__main__":
    sys.exit(main())
