# SPDX-License-Identifier: MPL-2.0
"""E01: Framework-Checkpoint erzeugen und in einem neutralen Host prüfen.

Der Checkpoint entsteht außerhalb der Arbeitskopie. Geprüft werden: Manifest
und Snapshot-Kennung (`framework_checkpoint.py --pruefen`), Manifest des
Übernahmewerkzeugs (`shell_uebernehmen.py --pruefen --mit-bento`),
Startfähigkeit und Versionen aus der Kopie, Shell- und Bento-Selbsttest aus
der Kopie, Import-Isolation (kein Glide-Fachmodul geladen), Konformität eines
fremden Hosts und der Bento-Referenzhost mit eigenen Themen. Alle Läufe in
eigenen Prozessen mit `-I` (keine Umgebungs- oder Arbeitsordnerpfade).
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

REPO = Path(__file__).resolve().parents[2]


def lauf(*args, cwd=None):
    ergebnis = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=cwd,
        timeout=600,
    )
    return ergebnis.returncode, (ergebnis.stdout or "") + (ergebnis.stderr or "")


def im_host(src, code, cwd):
    """Python isoliert (-I) mit nur dem Checkpoint im Suchpfad."""
    return lauf("-I", "-c", f"import sys; sys.path.insert(0, {str(src)!r}); " + code, cwd=cwd)


with tempfile.TemporaryDirectory(prefix="glide-ckpt-", ignore_cleanup_errors=True) as tmp:
    tmp = Path(tmp)
    ziel = tmp / "checkpoint"
    rc, out = lauf(str(REPO / "scripts/pflege/framework_checkpoint.py"), str(ziel))
    assert rc == 0, out
    daten = json.loads((ziel / "CHECKPOINT.json").read_text(encoding="utf-8"))
    src = ziel / "src"
    gepinnt = tmp / "checkpoint-aus-commit"
    rc, out = lauf(str(REPO / "scripts/pflege/framework_checkpoint.py"), str(gepinnt), "--commit", "HEAD")
    assert rc == 0, out
    pin = json.loads((gepinnt / "CHECKPOINT.json").read_text(encoding="utf-8"))
    assert pin["source_byte_contract"] == "git-blobs" and not pin["source_has_local_changes"], pin
    for datei in ("src/glide_bento/context.py", "src/glide_shell/ECOSYSTEM_CATALOG.json",
                  "src/glide_shell/brand_assets/glide.svg", "src/glide_shell/brand_assets/steps.svg",
                  "src/glide_shell/brand_assets/chess-and-chains.svg", "tools/framework_checkpoint.py",
                  "tools/glide_layout_qa.py"):
        if datei.startswith("src/"):
            quellpfad = "src/glide/" + datei.removeprefix("src/")
        elif datei == "tools/glide_layout_qa.py":
            quellpfad = "scripts/qa/" + Path(datei).name
        else:
            quellpfad = "scripts/pflege/" + Path(datei).name
        blob = subprocess.check_output(["git", "-C", str(REPO), "show", f"HEAD:./{quellpfad}"]) if not daten["source_has_local_changes"] else None
        if blob is not None:
            assert (gepinnt / datei).read_bytes() == blob, datei
    if not daten["source_has_local_changes"]:
        assert daten["snapshot_id"] == pin["snapshot_id"]
    # Format 2: Manifest in Codepunktreihenfolge der POSIX-Pfade, damit die Kennung auf allen Systemen gleich ist.
    for stand in (daten, pin):
        assert stand["version"] == 2 and stand["manifest_order"] == "posix-path-codepoint", stand["manifest_order"]
        assert [e["path"] for e in stand["files"]] == sorted(e["path"] for e in stand["files"])
    rc, out = lauf(str(REPO / "scripts/pflege/framework_checkpoint.py"), "--pruefen", str(ziel))
    assert rc == 0 and "unverändert" in out, out
    rc, out = lauf(str(REPO / "scripts/pflege/shell_uebernehmen.py"), "--pruefen", "--mit-bento", str(src))
    assert rc == 0, out
    # Keine Glide-Fachmodule, Berichte, fremde Bilder oder Benutzerpfade im Checkpoint.
    # Nur die explizit freigegebenen Produktlogos unter src/glide_shell/brand_assets/*.{svg,png} sind zulässig.
    namen = {e["path"] for e in daten["files"]}
    erlaubt = (
        "src/glide_shell/",
        "src/glide_bento/",
        "tools/shell_uebernehmen.py",
        "tools/framework_checkpoint.py",
        "tools/glide_layout_qa.py",
    )
    assert all(n.startswith(erlaubt) or n.endswith(("MANIFEST.json", "LICENSE")) for n in namen), namen
    brand_assets = {
        "src/glide_shell/brand_assets/glide.svg",
        "src/glide_shell/brand_assets/glide.png",
        "src/glide_shell/brand_assets/steps.svg",
        "src/glide_shell/brand_assets/steps.png",
        "src/glide_shell/brand_assets/chess-and-chains.svg",
        "src/glide_shell/brand_assets/chess-and-chains.png",
    }
    assert brand_assets <= namen, brand_assets - namen
    assert not any(
        n.endswith((".jpg", ".log", ".glidebackup", ".glideapp"))
        or (n.endswith(".png") and not n.startswith("src/glide_shell/brand_assets/"))
        for n in namen
    ), namen
    for e in daten["files"]:
        inhalt = (ziel / e["path"]).read_bytes()
        assert b"C:\\Users\\" not in inhalt and b"/Users/" not in inhalt.replace(b"/Users/<", b""), e["path"]
    # E02: Vertrag, Werkzeuge und Schnittstellenvergleich zur Fassung der Folgeprojekte (0.6.2).
    aenderung = daten["interface_changes"]
    assert aenderung["base_shell_version"] == "0.6.2" and not aenderung["removed"] and not aenderung["changed"], aenderung
    assert {"color_roles", "controls", "workspaces", "settings_registry"} <= set(aenderung["added_modules"])
    assert daten["compatibility"]["shell_compat_since"] == "0.6.2" and (ziel / "src/glide_shell/AKTUALISIERUNG.md").is_file()
    qa_info = daten.get("qa_interface") or {}
    assert qa_info.get("module") == "tools/glide_layout_qa.py" and qa_info.get("version") == "1.2.0", qa_info
    assert len(qa_info.get("supported_error_classes") or []) == 18, qa_info
    qa_path = str(ziel / "tools/glide_layout_qa.py")
    qa_host = tmp / "qa_host"
    qa_host.mkdir()
    rc, out = im_host(
        src,
        f"import importlib.util; s = importlib.util.spec_from_file_location('glide_layout_qa', {qa_path!r}); "
        "m = importlib.util.module_from_spec(s); s.loader.exec_module(m); "
        "assert m.QA_CONTRACT_VERSION == '1.2.0'; "
        "assert len(m.SUPPORTED_ERROR_CLASSES) == 18; "
        "assert callable(m.assert_outer_alignment) and callable(m.assert_empty_rows) "
        "and callable(m._visible_surface_bounds) and callable(m.assert_no_content_clipping) "
        "and callable(m.assert_vertical_alignment) and callable(m.assert_viewport_vertical_alignment) "
        "and callable(m.assert_scrollability_stability) and callable(m.assert_workspace_geometry) "
        "and callable(m.assert_row_geometry) and callable(m.assert_role_row_height) "
        "and callable(m.assert_grid_gaps) and callable(m.assert_no_double_scaling) "
        "and callable(m.measure_surface) and callable(m.assert_surface_matches_widget); "
        "print('glide_layout_qa OK')",
        qa_host,
    )
    assert rc == 0 and "glide_layout_qa OK" in out, out
    # Übernahme aus dem eingefrorenen Checkpoint selbst (tools/), nicht aus dem Glide-Arbeitsbaum.
    projekt = tmp / "projekt_aus_checkpoint" / "src"
    projekt.mkdir(parents=True)
    rc, out = lauf(str(ziel / "tools/shell_uebernehmen.py"), "--mit-bento", "--unsauber-erlauben", str(projekt))
    assert rc == 0, out
    kopie = json.loads((projekt / "glide_shell/SHELL_MANIFEST.json").read_text(encoding="utf-8"))
    assert kopie["framework_snapshot"] == daten["snapshot_id"] and kopie["shell_version"] == daten["shell_version"], kopie
    rc, out = lauf(str(ziel / "tools/shell_uebernehmen.py"), "--pruefen", "--mit-bento", str(projekt))
    assert rc == 0, out
    manipuliert = tmp / "checkpoint_manipuliert"
    shutil.copytree(ziel, manipuliert)
    manifest_datei = manipuliert / "CHECKPOINT.json"
    defekt = json.loads(manifest_datei.read_text(encoding="utf-8"))
    defekt["files"][0]["size"] += 1
    manifest_datei.write_text(json.dumps(defekt), encoding="utf-8")
    rc, out = lauf(str(REPO / "scripts/pflege/framework_checkpoint.py"), "--pruefen", str(manipuliert))
    assert rc == 1 and defekt["files"][0]["path"] in out, out
    shutil.copyfile(ziel / "CHECKPOINT.json", manifest_datei)
    with open(manipuliert / "src/glide_shell/motion.py", "a", encoding="utf-8") as datei:
        datei.write("\n# verändert\n")
    rc, out = lauf(str(manipuliert / "tools/shell_uebernehmen.py"), "--mit-bento", "--unsauber-erlauben", str(tmp / "p2" / "src"))
    assert rc == 3 and "motion.py" in out and not (tmp / "p2" / "src" / "glide_shell").exists(), out
    host = tmp / "neutraler_host"
    host.mkdir()
    rc, out = im_host(src, "import glide_shell, glide_bento; "
                           "assert not any(m in sys.modules for m in ('app','ui_design','i18n','planning','ai_workspace')), sorted(sys.modules); "
                           "print(glide_shell.SHELL_VERSION, glide_bento.BENTO_VERSION)", host)
    assert rc == 0 and out.split() == [daten["shell_version"], daten["bento_version"]], out
    for modul, erwartet in (("glide_shell.selftest", "16/16"), ("glide_bento.selftest", "16/16")):
        rc, out = im_host(src, f"import runpy; runpy.run_module({modul!r}, run_name='__main__')", host)
        assert rc == 0 and erwartet in out, (modul, out[-1500:])
    rc, out = im_host(src, "from glide_shell.controls import HeaderCard; assert callable(HeaderCard); print('HeaderCard OK')", host)
    assert rc == 0 and "HeaderCard OK" in out, out
    rc, out = im_host(
        src,
        "import tkinter as tk; from glide_shell import software_catalog; from glide_bento import BentoContext; "
        "from glide_bento.marketing import ProductAboutView; "
        "r = tk.Tk(); r.withdraw(); "
        "v = ProductAboutView(r, BentoContext(), software_catalog.load_ecosystem(), current_id='steps', language='de'); "
        "assert list(v.family_view.cards.keys()) == ['glide', 'chess-and-chains']; "
        "v.destroy(); r.destroy(); print('ProductAboutView OK')",
        host,
    )
    assert rc == 0 and "ProductAboutView OK" in out, out
    # Gegenprobe ohne -X utf8: fremder Host mit striktem cp1252-Kindprozess (-I) startet Bento-Selbsttest sauber.
    cp1252_probe = subprocess.run(
        [
            sys.executable, "-B", "-I", "-c",
            f"import io, runpy, sys; "
            f"sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='cp1252', errors='strict'); "
            f"sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='cp1252', errors='strict'); "
            f"sys.path.insert(0, {str(src)!r}); "
            f"runpy.run_module('glide_bento.selftest', run_name='__main__')",
        ],
        capture_output=True,
        cwd=host,
        timeout=600,
    )
    cp1252_out = cp1252_probe.stdout.decode("cp1252", errors="strict")
    cp1252_err = cp1252_probe.stderr.decode("cp1252", errors="strict")
    assert cp1252_probe.returncode == 0 and cp1252_err == "" and "16/16" in cp1252_out and "icon=\\u2713" in cp1252_out, (
        cp1252_probe.returncode, cp1252_out[-1500:], cp1252_err[-1500:]
    )
    # Fremder Host: eigenes Hauptmodul mit Shell und Bento, Konformität.
    shutil.copytree(src / "glide_shell", host / "glide_shell")
    shutil.copytree(src / "glide_bento", host / "glide_bento")
    (host / "main.py").write_text("import glide_shell.app_host\nimport glide_bento\n", encoding="utf-8")
    rc, out = im_host(src, f"from glide_shell import conformance; sys.exit(conformance.main([{str(host)!r}]))", host)
    assert rc == 0 and "conform" in out, out
    rc, out = im_host(src, f"exec(compile(open({str(REPO / 'tests/fixtures/bento_referenzhost/host.py')!r}, encoding='utf-8').read(), 'host.py', 'exec'))", host)
    assert rc == 0, out[-2000:]
    # E02: drei fachlich verschiedene neutrale Hosts (T377) auf derselben Kopie.
    rc, out = im_host(src, f"exec(compile(open({str(REPO / 'tests/fixtures/shell_referenzhosts/hosts.py')!r}, encoding='utf-8').read(), 'hosts.py', 'exec'))", host)
    assert rc == 0 and "Referenzhosts OK" in out, out[-2500:]
    print(f"test_framework_checkpoint: OK – Checkpoint {daten['snapshot_id'][:16]} (Shell {daten['shell_version']}, "
          f"Bento {daten['bento_version']}, {len(daten['files'])} Dateien); Manifest, Übernahmeprüfung, Selbsttests, "
          f"Import-Isolation, HeaderCard-API, Konformität, Bento-Referenzhost und Referenzhosts A/B/C aus der Kopie bestanden (Plattform: {sys.platform})")
