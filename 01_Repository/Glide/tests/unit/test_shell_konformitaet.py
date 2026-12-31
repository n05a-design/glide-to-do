# SPDX-License-Identifier: MPL-2.0
"""Shell 0.7.0: Versionsprüfung, Galerie-Register und Konformitätsprüfung (Master-Serie Teil 02).

Positiv gegen den echten Quellbaum, negativ gegen künstliche Projektbäume in
einem temporären Ordner: unzulässiger Import, privates Shell-Modul, Zyklus,
inkompatible Version und fehlende Galerie-Registrierung müssen erkannt werden.
"""
from pathlib import Path
import ast
import builtins
import shutil
import sys
import tempfile
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
sys.path.insert(0, str(SRC))

import glide_shell  # noqa: E402
from glide_shell import compat, conformance  # noqa: E402
from glide_shell.showcase import SHELL_COMPONENTS, ShowcaseEntry, ShowcaseRegistry, shell_entries  # noqa: E402


class Versionen(unittest.TestCase):
    def test_paketwerte(self):
        self.assertEqual(glide_shell.SHELL_VERSION, "0.27.1", "erwartete Shell-Fassung im aktuellen Quellstand")
        self.assertEqual(glide_shell.SHELL_COMPAT_SINCE, "0.6.2", "E02 erweitert nur kompatibel; Folgeprojekte mit 0.6.2 bleiben gültig")
        self.assertTrue(compat.compatible(glide_shell.SHELL_VERSION, "0.7.0", glide_shell.SHELL_COMPAT_SINCE))

    def test_regeln(self):
        self.assertTrue(compat.compatible("0.8.1", "0.7.0", "0.6.2"))
        self.assertFalse(compat.compatible("0.6.9", "0.7.0", "0.6.2"), "zu alte Shell")
        self.assertFalse(compat.compatible("0.9.0", "0.7.0", "0.9.0"), "Verbraucher vor einem inkompatiblen Schnitt")
        with self.assertRaises(ValueError):
            compat.parse_version("0.7")

    def test_require_shell_meldet_beide_faelle(self):
        with self.assertRaises(compat.ShellVersionError):
            compat.require_shell("0.8.0", "probe", installed="0.7.0", compat_since="0.6.2")
        with self.assertRaises(compat.ShellVersionError):
            compat.require_shell("0.7.0", "probe", installed="0.9.0", compat_since="0.9.0")
        self.assertEqual(compat.require_shell("0.7.0", "probe"), glide_shell.SHELL_VERSION)

    def test_bento_verlangt_passende_shell(self):
        import glide_bento
        self.assertEqual(glide_bento.BENTO_VERSION, "0.16.2")
        self.assertEqual(glide_bento.SHELL_MIN_VERSION, "0.27.1")

    def test_framework_annotationen_sind_python311_kompatibel(self):
        """Ohne `from __future__ import annotations` dürfen Annotationen keine später definierten Namen nutzen."""
        for paket in ("glide_shell", "glide_bento"):
            for datei in sorted((SRC / paket).glob("*.py")):
                if "-TVT" in datei.name or "-DESKTOP" in datei.name:
                    continue
                baum = ast.parse(datei.read_text(encoding="utf-8"), filename=str(datei))
                hat_future = any(
                    isinstance(k, ast.ImportFrom)
                    and k.module == "__future__"
                    and any(a.name == "annotations" for a in k.names)
                    for k in baum.body
                )
                if hat_future:
                    continue
                definiert = set(dir(builtins))
                befunde = []
                for anweisung in baum.body:
                    if isinstance(anweisung, ast.Import):
                        for a in anweisung.names:
                            definiert.add((a.asname or a.name).split(".")[0])
                    elif isinstance(anweisung, ast.ImportFrom):
                        for a in anweisung.names:
                            definiert.add(a.asname or a.name)
                    elif isinstance(anweisung, (ast.Assign, ast.AnnAssign)):
                        ziele = anweisung.targets if isinstance(anweisung, ast.Assign) else [anweisung.target]
                        for ziel in ziele:
                            if isinstance(ziel, ast.Name):
                                definiert.add(ziel.id)
                    elif isinstance(anweisung, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        for arg in (*anweisung.args.posonlyargs, *anweisung.args.args, *anweisung.args.kwonlyargs,
                                    *([anweisung.args.vararg] if anweisung.args.vararg else []),
                                    *([anweisung.args.kwarg] if anweisung.args.kwarg else [])):
                            if arg.annotation:
                                for name in (n.id for n in ast.walk(arg.annotation) if isinstance(n, ast.Name)):
                                    if name not in definiert:
                                        befunde.append((anweisung.lineno, anweisung.name, name))
                        if anweisung.returns:
                            for name in (n.id for n in ast.walk(anweisung.returns) if isinstance(n, ast.Name)):
                                if name not in definiert:
                                    befunde.append((anweisung.lineno, anweisung.name, name))
                        definiert.add(anweisung.name)
                    elif isinstance(anweisung, ast.ClassDef):
                        for teil in anweisung.body:
                            if isinstance(teil, (ast.FunctionDef, ast.AsyncFunctionDef)):
                                for arg in (*teil.args.posonlyargs, *teil.args.args, *teil.args.kwonlyargs,
                                            *([teil.args.vararg] if teil.args.vararg else []),
                                            *([teil.args.kwarg] if teil.args.kwarg else [])):
                                    if arg.annotation:
                                        for name in (n.id for n in ast.walk(arg.annotation) if isinstance(n, ast.Name)):
                                            if name not in definiert:
                                                befunde.append((teil.lineno, f"{anweisung.name}.{teil.name}", name))
                                if teil.returns:
                                    for name in (n.id for n in ast.walk(teil.returns) if isinstance(n, ast.Name)):
                                        if name not in definiert:
                                            befunde.append((teil.lineno, f"{anweisung.name}.{teil.name}", name))
                            elif isinstance(teil, ast.AnnAssign) and teil.annotation:
                                for name in (n.id for n in ast.walk(teil.annotation) if isinstance(n, ast.Name)):
                                    if name not in definiert:
                                        befunde.append((teil.lineno, anweisung.name, name))
                        definiert.add(anweisung.name)
                self.assertEqual(befunde, [], f"{paket}/{datei.name}: {befunde}")


# Tk ist in dieser Importprobe durch einen Stub ersetzt.
# GLIDE_PY311_PFLICHT=1 verlangt einen tatsächlichen Python-3.11-Interpreter.
IMPORTPROBE = r'''
import importlib, pathlib, sys, types, traceback
src = pathlib.Path(sys.argv[1])

class _Stub:
    def __init__(self, *a, **k): pass
    def __getattr__(self, name): return _Stub()
    def __call__(self, *a, **k): return _Stub()

class _StubModul(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        wert = type(name, (Exception,) if name.endswith("Error") else (_Stub,), {})
        setattr(self, name, wert)
        return wert

for name in ("tkinter", "tkinter.ttk", "tkinter.font", "tkinter.filedialog", "tkinter.messagebox",
             "tkinter.simpledialog", "tkinter.colorchooser", "tkinter.dnd", "_tkinter"):
    modul = _StubModul(name)
    modul.__path__ = []
    sys.modules[name] = modul
    if "." in name:
        setattr(sys.modules[name.rsplit(".", 1)[0]], name.rsplit(".", 1)[1], modul)
sys.path.insert(0, str(src))
fehler, ok = [], 0
for paket in ("glide_shell", "glide_bento"):
    for datei in sorted((src / paket).glob("*.py")):
        if "-TVT" in datei.name or "-DESKTOP" in datei.name:
            continue
        name = paket if datei.stem == "__init__" else f"{paket}.{datei.stem}"
        try:
            importlib.import_module(name)
            ok += 1
        except BaseException as exc:
            fehler.append(f"{name}: {type(exc).__name__}: {exc}")
print(f"Python {sys.version.split()[0]} · {ok} Module importiert · {len(fehler)} Fehler")
for f in fehler:
    print("FEHLER", f)
sys.exit(1 if fehler else 0)
'''
GEGENPROBE_COMMIT = "93bd1124a8d5e275edbe3d09365154b9ce327049"  # Bento 0.5.0, vor dem 3.11-Importfix (V1.105)


def interpreter_311():
    import os
    import shutil
    import subprocess
    kandidaten = [os.environ.get("GLIDE_PYTHON311"), shutil.which("python3.11")]
    if sys.version_info[:2] == (3, 11):
        kandidaten.append(sys.executable)
    gefunden = {}
    for pfad in filter(None, kandidaten):
        try:
            version = subprocess.run([pfad, "-c", "import sys; print('%d.%d' % sys.version_info[:2])"],
                                     capture_output=True, text=True, timeout=60).stdout.strip()
        except OSError:
            continue
        if version == "3.11":
            gefunden.setdefault(version, pfad)
    return gefunden


class Python311Importprobe(unittest.TestCase):
    def interpreter(self):
        import os
        gefunden = interpreter_311()
        if not gefunden:
            if os.environ.get("GLIDE_PY311_PFLICHT") == "1":
                self.fail("GLIDE_PY311_PFLICHT=1, aber kein Python 3.11 gefunden (GLIDE_PYTHON311 setzen)")
            self.skipTest("kein Python 3.11 verfügbar (GLIDE_PYTHON311 oder python3.11)")
        return gefunden

    def probe(self, python, quelle):
        import subprocess
        with tempfile.TemporaryDirectory() as boden:
            skript = Path(boden) / "importprobe.py"
            skript.write_text(IMPORTPROBE, encoding="utf-8")
            e = subprocess.run([python, "-B", "-I", str(skript), str(quelle)],
                               capture_output=True, text=True, encoding="utf-8", timeout=300)
        return e.returncode, e.stdout + e.stderr

    def test_framework_importiert_vor_pep649_mit_tk_stub(self):
        anzahl = len([d for p in ("glide_shell", "glide_bento") for d in (SRC / p).glob("*.py")
                      if "-TVT" not in d.name and "-DESKTOP" not in d.name])
        for version, python in self.interpreter().items():
            with self.subTest(python=version):
                rc, out = self.probe(python, SRC)
                self.assertEqual(rc, 0, out)
                self.assertIn(f"{anzahl} Module importiert · 0 Fehler", out)

    def test_gegenprobe_bento_050_ist_rot(self):
        import subprocess
        import tarfile
        gefunden = self.interpreter()
        wurzel = SRC.parents[1]
        if subprocess.run(["git", "-C", str(wurzel), "rev-parse", "--verify", "--quiet", GEGENPROBE_COMMIT + "^{commit}"],
                          capture_output=True).returncode != 0:
            import os
            if os.environ.get("GLIDE_PY311_PFLICHT") == "1":
                self.fail("Gegenprobe-Commit 93bd1124 nicht verfügbar")
            self.skipTest("Gegenprobe-Commit 93bd1124 nicht verfügbar (flacher Klon)")
        with tempfile.TemporaryDirectory() as boden:
            archiv = Path(boden) / "alt.tar"
            subprocess.run(["git", "-C", str(wurzel), "archive", "-o", str(archiv), GEGENPROBE_COMMIT,
                            "src/glide/glide_shell", "src/glide/glide_bento"], check=True, capture_output=True)
            with tarfile.open(archiv) as tar:
                if hasattr(tarfile, "data_filter"):
                    tar.extractall(boden, filter="data")
                else:
                    tar.extractall(boden)
            for version, python in gefunden.items():
                with self.subTest(python=version):
                    rc, out = self.probe(python, Path(boden) / "src/glide")
                    self.assertEqual(rc, 1, out)
                    self.assertIn("glide_bento.layout: NameError: name 'BentoCardSpec' is not defined", out)


class Register(unittest.TestCase):
    def test_shell_eintraege_vollstaendig(self):
        registry = ShowcaseRegistry(shell_entries())
        self.assertEqual(registry.coverage(SHELL_COMPONENTS), [])
        self.assertTrue(all(e.build for e in registry))
        self.assertTrue(all(e.version == glide_shell.SHELL_VERSION for e in registry))

    def test_doppelte_kennung_und_fehlende_angaben(self):
        registry = ShowcaseRegistry(shell_entries())
        with self.assertRaises(ValueError):
            registry.register(shell_entries()[0])
        with self.assertRaises(ValueError):
            ShowcaseEntry("x", "", framework="f", version="1", module="m", summary="s")

    def test_fehlende_registrierung_wird_erkannt(self):
        registry = ShowcaseRegistry(shell_entries()[1:])
        self.assertEqual(registry.coverage(SHELL_COMPONENTS), [SHELL_COMPONENTS[0]])
        self.assertTrue(any("no productive usage" in p for p in registry.problems()))
        ohne = ShowcaseEntry("x.y", "Y", framework="f", version="1", module="m", summary="s", used_in=("a",))
        self.assertEqual(ShowcaseRegistry([ohne]).problems(), ["x.y: no builder"])


class Konformitaet(unittest.TestCase):
    def setUp(self):
        self.temp = Path(tempfile.mkdtemp(prefix="glide-konform-"))
        for paket in ("glide_shell", "glide_bento"):
            shutil.copytree(SRC / paket, self.temp / paket, ignore=shutil.ignore_patterns("__pycache__", "*.md"))
        (self.temp / "host.py").write_text("from glide_shell import modal_session\nimport glide_bento\n", encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.temp, ignore_errors=True)

    def regeln(self):
        return sorted({f.rule for f in conformance.check_project(self.temp)})

    def test_echter_quellbaum_ist_konform(self):
        self.assertEqual(conformance.check_project(SRC), [])

    def test_kopie_ist_konform(self):
        self.assertEqual(self.regeln(), [])

    def test_shell_importiert_host_oder_bento(self):
        with open(self.temp / "glide_shell" / "motion.py", "a", encoding="utf-8") as datei:
            datei.write("\nimport host\nimport glide_bento\n")
        self.assertEqual(self.regeln(), ["shell-imports"])

    def test_bento_importiert_fachlogik_oder_privates(self):
        with open(self.temp / "glide_bento" / "layout.py", "a", encoding="utf-8") as datei:
            datei.write("\nimport host\nfrom glide_shell import _intern\n")
        befunde = conformance.check_project(self.temp)
        self.assertEqual({f.rule for f in befunde}, {"bento-imports"})
        self.assertEqual(len(befunde), 2)

    def test_host_nutzt_nicht_oeffentliches_modul(self):
        (self.temp / "host.py").write_text("from glide_shell import _intern\nimport glide_shell.geheim\n", encoding="utf-8")
        self.assertEqual([f.rule for f in conformance.check_project(self.temp)], ["public-api", "public-api"])

    def test_host_api_fehlender_name(self):
        """E02, Regel host-api: ein Host, der gegen eine andere Shell-Fassung geschrieben ist, fällt vor dem Import auf."""
        (self.temp / "host.py").write_text("from glide_shell.app_host import AppHost, gibt_es_nicht\n"
                                           "from glide_shell.controls import ShellButton, _font\n", encoding="utf-8")
        befunde = conformance.check_project(self.temp)
        self.assertEqual(sorted((f.rule, f.message.split(" ")[0]) for f in befunde),
                         [("host-api", "glide_shell.app_host.gibt_es_nicht"), ("host-api", "glide_shell.controls._font")])

    def test_host_api_erkennt_python_quellkodierung(self):
        host = self.temp / "host.py"
        shell = self.temp / "glide_shell"
        quellen = {
            "UTF-8-BOM": "from glide_shell.compat import parse_version\n".encode("utf-8-sig"),
            "Latin-1": "# coding: latin-1\n# Größe\nfrom glide_shell.compat import parse_version\n".encode("latin-1"),
        }
        for kodierung, quelle in quellen.items():
            with self.subTest(kodierung=kodierung):
                host.write_bytes(quelle)
                self.assertEqual(conformance.host_api_findings(shell, host), [])
        host.write_bytes("from glide_shell.compat import nicht_vorhanden\n".encode("utf-8-sig"))
        befunde = conformance.host_api_findings(shell, host)
        self.assertEqual(len(befunde), 1)
        self.assertEqual((befunde[0].rule, befunde[0].line), ("host-api", 1))
        self.assertIn("nicht_vorhanden", befunde[0].message)

    def test_host_api_aeltere_kopie(self):
        """Ein Host mit 0.10.0-Bausteinen gegen eine Kopie ohne `controls.py` meldet das fehlende Modul."""
        (self.temp / "host.py").write_text("from glide_shell.controls import ShellButton\n", encoding="utf-8")
        (self.temp / "glide_shell" / "controls.py").unlink()
        self.assertIn("host-api", self.regeln())

    def test_farben_ohne_private_shell_api(self):
        from glide_bento.charts import _mix
        self.assertEqual(_mix("#000000", " #ffffff ", 0.5), "#808080")
        self.assertEqual(_mix("#123456", "#abcdef", 0), "#123456")
        self.assertEqual(_mix("#123456", "invalid", 1), "#123456")

    def test_paketgrenzen_und_alias(self):
        (self.temp / "glide_shell" / "probe.py").write_text("import glide_shell_extension\n")
        (self.temp / "glide_bento" / "probe.py").write_text("from glide_shell.controls import _hidden\n")
        (self.temp / "probe.py").write_text("import glide_shell.controls as ctl\nctl._hidden()\n")
        findings = conformance.check_project(self.temp)
        self.assertIn("shell-imports", {f.rule for f in findings})
        self.assertEqual(len([f for f in findings if f.rule == "host-api" and "_hidden" in f.message]), 2)

    def test_zyklus(self):
        with open(self.temp / "glide_bento" / "tokens.py", "a", encoding="utf-8") as datei:
            datei.write("\nfrom . import grid\n")
        self.assertIn("cycles", self.regeln())

    def _mutate_required_shell(self, replacement):
        from glide_bento import SHELL_MIN_VERSION

        kopf = self.temp / "glide_bento" / "__init__.py"
        source = kopf.read_text(encoding="utf-8")
        original = f'SHELL_MIN_VERSION = "{SHELL_MIN_VERSION}"'
        self.assertEqual(source.count(original), 1)
        kopf.write_text(source.replace(original, replacement), encoding="utf-8")

    def test_inkompatible_version(self):
        self._mutate_required_shell('SHELL_MIN_VERSION = "1.0.0"')
        self.assertEqual(self.regeln(), ["versions"])

    def test_fehlende_mindestversion(self):
        self._mutate_required_shell("")
        self.assertEqual(self.regeln(), ["versions"])


if __name__ == "__main__":
    unittest.main()
