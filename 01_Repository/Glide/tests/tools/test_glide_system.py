#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""System-und-Modulpflege: verbindliche Glide-System-Inventarprüfung.

Kontrolliert tatsächliche Quelldateien und die benannten Unit-, Integrations- und
Werkzeugdateien. Features/Bausteine/Risiken bleiben redaktionelle Register; ihre
eindeutigen IDs und die vereinbarten Abschnittsmarker werden ebenfalls geprüft.
Die Prüfung beweist Vollständigkeit, nicht die erfolgreiche Ausführung der Tests.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTER = ROOT / "src" / "glide" / "README.md"
SECTION = re.compile(r"<!-- GLIDE-SYSTEM:([A-Z]+)-(START|END) -->")
ROW = re.compile(r"^\|\s*([MFBQTG]\d{2,3})\s*\|", re.MULTILINE)
MODULE = re.compile(r"^\|\s*(M\d{3})\s*\|\s*\[`([^`]+\.pyw?)`\]\(([^)]+)\)\s*\|", re.MULTILINE)
TEST = re.compile(r"^\|\s*(T\d{3})\s*\|\s*\[`([^`]+\.py)`\]\(([^)]+)\)\s*\|", re.MULTILINE)
PARTS = ("MODULES", "FEATURES", "PACKAGES", "RISKS", "TESTS")


def sections(document: str) -> dict[str, str]:
    marks = [(m.group(1), m.group(2), m.start(), m.end()) for m in SECTION.finditer(document)]
    result = {}
    for part in PARTS:
        start = [m for m in marks if m[0] == part and m[1] == "START"]
        end = [m for m in marks if m[0] == part and m[1] == "END"]
        if len(start) != 1 or len(end) != 1 or end[0][2] <= start[0][3]:
            raise ValueError("Abschnittsmarker fehlen/stehen falsch: " + part)
        result[part] = document[start[0][3]:end[0][2]]
    return result


def registry() -> tuple[str, dict[str, str]]:
    content = REGISTER.read_text(encoding="utf-8")
    return content, sections(content)


def actual_source_modules() -> set[str]:
    # Seit D95 liegt die Shell als Unterpaket `glide_shell`, seit D100 Bento als `glide_bento`;
    # ihre Dateien stehen mit relativem Pfad im Register (etwa `glide_bento/card.py`).
    quelle = ROOT / "src" / "glide"
    flach = {p.name for p in quelle.iterdir() if p.is_file() and p.suffix in (".py", ".pyw")}
    shell = {p.relative_to(quelle).as_posix() for p in (quelle / "glide_shell").glob("*.py") if p.is_file()}
    bento = {p.relative_to(quelle).as_posix() for p in (quelle / "glide_bento").glob("*.py") if p.is_file()}
    return flach | shell | bento


def actual_test_paths() -> set[str]:
    return {p.relative_to(ROOT).as_posix()
            for folder in ("unit", "integration", "tools")
            for p in (ROOT / "tests" / folder).glob("*.py") if p.is_file()}


class SystemUndModulpflegeTests(unittest.TestCase):
    def test_startseitenmanifest_deklariert_pruefbaren_hostvertrag(self):
        manifest = json.loads((ROOT / "GLIDE_INTEGRATION_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual((manifest["format"], manifest["version"], manifest["host"]),
                         ("glide-integration-manifest", 1, "glide"))
        provenance = manifest["provenance"]
        self.assertRegex(provenance["framework_checkpoint"], r"^[a-f0-9]{16}$")
        for package in ("shell", "bento"):
            source = (ROOT / "src/glide" / f"glide_{package}" / "__init__.py").read_text(encoding="utf-8")
            self.assertRegex(source, rf'{package.upper()}_VERSION = "{re.escape(provenance[package])}"')
        home = manifest["home"]
        self.assertEqual(home["contract"], 1)
        self.assertEqual(home["exceptions"], [])
        self.assertEqual(home["planner"], "glide_bento.BentoLayoutPlanner")
        self.assertLessEqual(set(home["featured_cards"]), set(home["core_cards"]))
        self.assertEqual(home["default_cards"][:len(home["core_cards"])], home["core_cards"])
        for path in [*home["checks"], *home["host_data"],
                     *(home[key].split("::")[0] for key in ("entry", "spec_provider", "host_actions"))]:
            self.assertTrue((ROOT / path).is_file(), path)
        design, anchor = home["design"].split("#")
        document = (ROOT / design).read_text(encoding="utf-8").casefold()
        self.assertIn(anchor.replace("-", " "), document)
        header = manifest["header"]
        self.assertEqual(header["contract"], "D112")
        self.assertEqual(header["component"], "glide_shell.controls.HeaderCard")
        self.assertEqual(header["exceptions"], [])
        self.assertIn("HeaderCard", (ROOT / "src/glide/glide_shell/controls.py").read_text(encoding="utf-8"))
        for path in (header["host"].split("::")[0], header["tools_sync"].split("::")[0], *header["checks"]):
            self.assertTrue((ROOT / path).is_file(), path)
        design, anchor = header["design"].split("#")
        document = (ROOT / design).read_text(encoding="utf-8").casefold()
        self.assertIn(anchor.replace("-", " "), document)

    def test_summary_counts_match_the_actual_registers(self):
        document, parts = registry()
        counts = {
            "Python-Quelldateien": len(actual_source_modules()),
            "Features": len(ROW.findall(parts["FEATURES"])),
            "Bausteinpakete": len(ROW.findall(parts["PACKAGES"])),
            "QA-/Architekturrisiken": len(ROW.findall(parts["RISKS"])),
            "Test-/Werkzeugdateien": len(actual_test_paths()),
        }
        for label, count in counts.items():
            self.assertRegex(document, r"(?m)^\| " + re.escape(label) + r" \| " + str(count) + r" \|", label)
        app_version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertIn(" · Glide " + app_version + " · Glide-System V", document.splitlines()[2])

    def test_bereiche_und_eindeutige_ids(self):
        document, sections_by_name = registry()
        version = (ROOT / "GLIDE_SYSTEM_VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(version, r"^\d+\.\d+(?:\.\d+)?$")
        self.assertTrue(document.startswith("# Glide-System V" + version + "\n"))
        self.assertRegex(document.splitlines()[2], r"^Stand \d{2}\.\d{2}\.\d{4} · Glide \d+\.\d+\.\d+ · Glide-System V" + re.escape(version) + r"\b")
        self.assertIn("| **V" + version + "** |", document, "Versionsverlauf pflegen")
        self.assertIn("## 7. System-und-Modulpflege", document)
        expected = {"MODULES": ("M", 94), "FEATURES": ("F", 127),
                    "PACKAGES": ("B", 22), "RISKS": ("Q", 25)}
        for section, (prefix, count) in expected.items():
            ids = ROW.findall(sections_by_name[section])
            self.assertTrue(ids, section)
            self.assertTrue(all(i.startswith(prefix) for i in ids), section)
            self.assertEqual(len(ids), len(set(ids)), section)
            # IDs may expand as Glide grows, but existing registers must not shrink.
            self.assertGreaterEqual(len(ids), count, section)
        # Testkennungen stehen in mehreren Tabellen; jede darf es nur einmal geben
        # (T313 war bis V1.37 doppelt vergeben).
        tests = re.findall(r"(?m)^\| (T\d+) \|", document)
        doppelt = sorted({t for t in tests if tests.count(t) > 1})
        self.assertEqual(doppelt, [], "Testkennungen doppelt vergeben")

    def test_modulliste_entspricht_quellverzeichnis(self):
        _, parts = registry()
        entries = MODULE.findall(parts["MODULES"])
        names = [name for _, name, _ in entries]
        self.assertEqual(len(names), len(set(names)), "Doppelte Moduleinträge")
        self.assertEqual(set(names), actual_source_modules(),
                         "Neue/gelöschte Quelldateien im Glide-System pflegen")
        for _, name, target in entries:
            self.assertEqual(target, name, "Modullink muss lokale Quelldatei sein")
            self.assertTrue((REGISTER.parent / target).is_file())

    def test_testkatalog_entspricht_testdateien(self):
        _, parts = registry()
        entries = TEST.findall(parts["TESTS"])
        paths = []
        for _, filename, link in entries:
            self.assertTrue(link.startswith("../../tests/"), filename)
            absolute = (REGISTER.parent / link).resolve()
            self.assertTrue(absolute.is_file(), filename)
            self.assertEqual(filename, absolute.name)
            paths.append(absolute.relative_to(ROOT).as_posix())
        self.assertEqual(len(paths), len(set(paths)), "Doppelte Testdateieinträge")
        self.assertEqual(set(paths), actual_test_paths(),
                         "Neue/gelöschte Test- und Werkzeugdateien im Glide-System pflegen")

    def test_kein_weiteres_aktives_modulregister(self):
        arch = (ROOT / "docs" / "02_ARCHITECTURE.md").read_text(encoding="utf-8")
        packaging = (ROOT / "packaging" / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("| Datei | Aufgabe | Seit |", arch)
        self.assertNotIn("`glide_start.py`, `drawing.py`, `drawing_image.py`", packaging)
        self.assertIn("Glide-System", arch)
        self.assertIn("Glide-System", packaging)

    def test_aktive_dokumente_nennen_aktuelle_framework_und_systemversionen(self):
        sys_ver = (ROOT / "GLIDE_SYSTEM_VERSION").read_text(encoding="utf-8").strip()
        shell_init = (ROOT / "src" / "glide" / "glide_shell" / "__init__.py").read_text(encoding="utf-8")
        bento_init = (ROOT / "src" / "glide" / "glide_bento" / "__init__.py").read_text(encoding="utf-8")
        shell_ver = re.search(r'SHELL_VERSION\s*=\s*"([^"]+)"', shell_init).group(1)
        bento_ver = re.search(r'BENTO_VERSION\s*=\s*"([^"]+)"', bento_init).group(1)
        shell_min = re.search(r'SHELL_MIN_VERSION\s*=\s*"([^"]+)"', bento_init).group(1)
        arbeitsrichtung = (ROOT / "docs" / "ARBEITSRICHTUNG.md").read_text(encoding="utf-8")
        max_d = max(int(m) for m in re.findall(r"\bD(\d{2,3})\b", arbeitsrichtung))
        projekt = ROOT.parents[1]

        erwartungen = [
            (projekt / "README.md", [f"V{sys_ver}", f"Shell {shell_ver}", f"Bento {bento_ver}"]),
            (projekt / "README.de.md", [f"V{sys_ver}", f"Shell {shell_ver}", f"Bento {bento_ver}"]),
            (projekt / "AGENTS.md", [f"V{sys_ver}", f"Shell {shell_ver}", f"Bento {bento_ver}", f"D01–D{max_d}"]),
            (projekt / "CLAUDE.md", [f"V{sys_ver}", f"Shell {shell_ver}", f"Bento {bento_ver}", f"D01–D{max_d}"]),
            (projekt / "00_Arbeitsvorbereitung" / "Glide_Uebergabe.md", [f"V{sys_ver}", f"Shell {shell_ver}", f"Bento {bento_ver}", f"D01–D{max_d}"]),
            (ROOT / "AGENTS.md", [f"D01–D{max_d}"]),
            (ROOT / "README.md", [f"V{sys_ver}", f"Shell {shell_ver}", f"Bento {bento_ver}"]),
            (ROOT / "docs" / "00_INDEX.md", [f"V{sys_ver}", f"D01–D{max_d}"]),
            (ROOT / "docs" / "02_ARCHITECTURE.md", [f"V{sys_ver}", f"Shell {shell_ver}", f"Bento {bento_ver}"]),
            (ROOT / "docs" / "GLIDE_SHELL_KI_HANDBUCH.md", [f"V{sys_ver}", f"Shell {shell_ver}"]),
            (ROOT / "docs" / "GLIDE_BENTO_SYSTEM_KONZEPT.md", [f"V{sys_ver}", f"Bento {bento_ver}", shell_min]),
            (ROOT / "src" / "glide" / "glide_shell" / "KI_ANLEITUNG_NEUE_PROJEKTE.md", [f"Shell {shell_ver}"]),
            (ROOT / "src" / "glide" / "glide_shell" / "AI_GUIDE_NEW_PROJECTS.md", [f"Shell {shell_ver}"]),
            (ROOT / "src" / "glide" / "glide_bento" / "README.de.md", [f"V{sys_ver}", f"Bento {bento_ver}", f"`{shell_min}`"]),
            (ROOT / "src" / "glide" / "glide_bento" / "README.md", [f"V{sys_ver}", f"Bento {bento_ver}", f"`{shell_min}`"]),
            (ROOT / "src" / "glide" / "glide_bento" / "BENTO_DESIGN_CONTRACT.md", [f"V{sys_ver}", bento_ver, shell_min]),
        ]
        for pfad, tokens in erwartungen:
            befunde = check_active_versions(pfad.read_text(encoding="utf-8"), tokens)
            self.assertEqual(befunde, [], f"{pfad.name}: fehlende aktuelle Versionsangaben {befunde}")

    def test_public_readme_framework_status_line(self):
        system = (ROOT / "GLIDE_SYSTEM_VERSION").read_text(
            encoding="utf-8"
        ).strip()

        shell = re.search(
            r'SHELL_VERSION\s*=\s*"([^"]+)"',
            (ROOT / "src/glide/glide_shell/__init__.py").read_text(
                encoding="utf-8"
            ),
        ).group(1)

        bento = re.search(
            r'BENTO_VERSION\s*=\s*"([^"]+)"',
            (ROOT / "src/glide/glide_bento/__init__.py").read_text(
                encoding="utf-8"
            ),
        ).group(1)

        project = ROOT.parents[1]

        for filename, label in (
            ("README.md", "Glide System"),
            ("README.de.md", "Glide-System"),
        ):
            with self.subTest(filename=filename):
                text = (project / filename).read_text(encoding="utf-8")

                lines = re.findall(
                    r"(?m)^(?:Status as of|Stand) "
                    r"\d{2}\.\d{2}\.\d{4} \u00b7 .+$",
                    text,
                )

                self.assertEqual(len(lines), 1)

                expected = (
                    f"\u00b7 {label} V{system} "
                    f"\u00b7 Glide Shell {shell} "
                    f"\u00b7 Glide Bento {bento}"
                )

                self.assertTrue(
                    lines[0].endswith(expected),
                    f"{filename}: stale framework status line",
                )

        # Diese README beschreibt den gelieferten Ordner. Er bleibt zwischen
        # zwei Versionswechseln beim veröffentlichten Stand.
        folder = project / "07_Python-Versionen"
        delivery = (folder / "README.md").read_text(encoding="utf-8")
        for package, name, layer in (
            ("glide_shell", "SHELL_VERSION", "C"),
            ("glide_bento", "BENTO_VERSION", "B"),
        ):
            delivered = re.search(
                rf'(?m)^{name}\s*=\s*"([^"]+)"',
                (folder / package / "__init__.py").read_text(encoding="utf-8"),
            ).group(1)
            self.assertIn(
                f"`{package}/` (Ebene {layer}, {delivered})", delivery
            )

    def test_framework_handbuecher_nennen_alle_module(self):
        shell_stems = sorted(p.stem for p in (ROOT / "src" / "glide" / "glide_shell").glob("*.py") if p.name != "__init__.py")
        bento_stems = sorted(p.stem for p in (ROOT / "src" / "glide" / "glide_bento").glob("*.py") if p.name != "__init__.py")
        for doc in (
            ROOT / "docs" / "GLIDE_SHELL_KI_HANDBUCH.md",
            ROOT / "src" / "glide" / "glide_shell" / "README.de.md",
            ROOT / "src" / "glide" / "glide_shell" / "README.md",
            ROOT / "src" / "glide" / "glide_shell" / "KI_ANLEITUNG_NEUE_PROJEKTE.md",
            ROOT / "src" / "glide" / "glide_shell" / "AI_GUIDE_NEW_PROJECTS.md",
        ):
            fehlend = missing_module_mentions(doc.read_text(encoding="utf-8"), shell_stems)
            self.assertEqual(fehlend, [], f"{doc.name}: fehlende Shell-Module {fehlend}")
        for doc in (
            ROOT / "docs" / "GLIDE_BENTO_SYSTEM_KONZEPT.md",
            ROOT / "src" / "glide" / "glide_bento" / "README.de.md",
            ROOT / "src" / "glide" / "glide_bento" / "README.md",
        ):
            fehlend = missing_module_mentions(doc.read_text(encoding="utf-8"), bento_stems)
            self.assertEqual(fehlend, [], f"{doc.name}: fehlende Bento-Module {fehlend}")

    def test_gemini_wissensbasis_als_historisch_gekennzeichnet(self):
        gemini_dir = ROOT / "docs" / "ai" / "gemini"
        dateien = sorted(gemini_dir.glob("*.md"))
        self.assertGreaterEqual(len(dateien), 26)
        for pfad in dateien:
            text = pfad.read_text(encoding="utf-8")
            self.assertIn("status: historical-snapshot-superseded", text, pfad.name)
            self.assertRegex(text, r'(?m)^verified_at:\s*"2026-11-(?:19|22)"$', pfad.name)

    def test_konsistenzpruefung_gegenproben(self):
        """Kalibrierte Gegenproben: tatsächliche Widersprüche müssen zuverlässig gemeldet werden."""
        self.assertEqual(
            check_active_versions("Stand 24.11.2026 · V1.87 · Shell 0.9.0", ["V1.102", "Shell 0.12.0"]),
            ["V1.102", "Shell 0.12.0"],
        )
        self.assertEqual(
            missing_module_mentions("Enthält card und grid, sonst nichts.", ["card", "grid", "charts", "data"]),
            ["charts", "data"],
        )
        assets = ROOT / "src" / "glide" / "glide_shell" / "brand_assets"
        for name in ("glide.svg", "glide.png", "steps.svg", "steps.png", "chess-and-chains.svg", "chess-and-chains.png"):
            self.assertTrue((assets / name).is_file(), f"fehlende Markenressource: {name}")

    def test_uebergabe_ohne_veraltete_aktiv_anweisungen(self):
        repo_root = ROOT.parents[1]
        uebergabe = (repo_root / "00_Arbeitsvorbereitung" / "Glide_Uebergabe.md").read_text(encoding="utf-8")
        self.assertEqual(find_stale_handover_markers(uebergabe), [])
        sys_ver = (ROOT / "GLIDE_SYSTEM_VERSION").read_text(encoding="utf-8").strip()
        shell_ver = re.search(r'SHELL_VERSION\s*=\s*"([^"]+)"', (ROOT / "src" / "glide" / "glide_shell" / "__init__.py").read_text(encoding="utf-8")).group(1)
        bento_ver = re.search(r'BENTO_VERSION\s*=\s*"([^"]+)"', (ROOT / "src" / "glide" / "glide_bento" / "__init__.py").read_text(encoding="utf-8")).group(1)
        self.assertEqual(check_active_versions(uebergabe, [f"V{sys_ver}", f"Glide Shell {shell_ver}", f"Glide Bento {bento_ver}"]), [])

    def test_brand_assets_und_framework_kompatibilitaet(self):
        import json
        shell_init = (ROOT / "src" / "glide" / "glide_shell" / "__init__.py").read_text(encoding="utf-8")
        bento_init = (ROOT / "src" / "glide" / "glide_bento" / "__init__.py").read_text(encoding="utf-8")
        shell_ver = re.search(r'SHELL_VERSION\s*=\s*"([^"]+)"', shell_init).group(1)
        compat_since = re.search(r'SHELL_COMPAT_SINCE\s*=\s*"([^"]+)"', shell_init).group(1)
        shell_min = re.search(r'SHELL_MIN_VERSION\s*=\s*"([^"]+)"', bento_init).group(1)
        self.assertEqual(check_framework_compatibility(shell_ver, shell_min, compat_since), [])
        catalog_path = ROOT / "src" / "glide" / "glide_shell" / "ECOSYSTEM_CATALOG.json"
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        self.assertEqual(missing_catalog_brand_assets(catalog, ROOT / "src" / "glide" / "glide_shell"), [])

    def test_abschlussregel_22_punkte_verankert(self):
        agents_text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        pflege_text = (ROOT / "docs" / "DOKUMENTENPFLEGE.md").read_text(encoding="utf-8")
        self.assertIn("22-Punkte-Regel", agents_text)
        self.assertIn("22. **Git- und Lieferstatus:**", agents_text)
        self.assertIn("22-Punkte-Abschlussregel", pflege_text)
        for name, needle in (
            ("KI_ANLEITUNG_NEUE_PROJEKTE.md", "22-Punkte-Prüfung"),
            ("AI_GUIDE_NEW_PROJECTS.md", "22-point check"),
        ):
            text = (ROOT / "src" / "glide" / "glide_shell" / name).read_text(encoding="utf-8")
            self.assertIn(needle, text)
            section = text[text.index(needle):text.index(needle) + 900]
            for forbidden in ("1.0.3", "1.2.0", "V1.10"):
                self.assertNotIn(forbidden, section, f"{name}: Glide-Versionsnummer in portabler Abschlussregel")

    def test_konsistenz_gegenproben(self):
        self.assertEqual(
            find_stale_handover_markers("Stand alt. Nächster Schritt ist Teil 05. Danach Stapel #161."),
            ["Nächster Schritt ist Teil 05", "Stapel #161"],
        )
        self.assertTrue(
            check_framework_compatibility("0.12.0", "0.10.0", "0.11.0"),
            "Incompatible SHELL_COMPAT_SINCE > SHELL_MIN_VERSION must fail",
        )
        fake_catalog = {"products": [{"id": "demo", "logo": "brand_assets/does-not-exist.svg"}]}
        self.assertEqual(
            missing_catalog_brand_assets(fake_catalog, ROOT / "src" / "glide" / "glide_shell"),
            ["brand_assets/does-not-exist.svg", "brand_assets/does-not-exist.png"],
        )


def find_stale_handover_markers(text: str) -> list[str]:
    """Meldet veraltete aktive Übergabeanweisungen."""
    markers = ("Nächster Schritt ist Teil 05", "Stapel #161", "17c06424")
    return [m for m in markers if m in text]


def check_framework_compatibility(shell_ver: str, shell_min: str, compat_since: str) -> list[str]:
    """Prüft SHELL_VERSION >= SHELL_MIN_VERSION >= SHELL_COMPAT_SINCE."""
    def parse(v: str) -> tuple[int, ...]:
        return tuple(int(p) for p in v.split("."))
    errors = []
    if parse(shell_ver) < parse(shell_min):
        errors.append(f"SHELL_VERSION {shell_ver} < SHELL_MIN_VERSION {shell_min}")
    if parse(shell_min) < parse(compat_since):
        errors.append(f"SHELL_MIN_VERSION {shell_min} < SHELL_COMPAT_SINCE {compat_since}")
    return errors


def missing_catalog_brand_assets(catalog: dict, shell_dir: Path) -> list[str]:
    """Prüft, ob jede im Katalog referenzierte Markenressource als SVG und PNG vorliegt."""
    missing = []
    for prod in catalog.get("products", ()):
        svg_rel = prod.get("logo", "")
        if not svg_rel:
            missing.append(f"{prod.get('id', '?')}:logo")
            continue
        png_rel = svg_rel[:-4] + ".png" if svg_rel.endswith(".svg") else svg_rel + ".png"
        for rel in (svg_rel, png_rel):
            if not (shell_dir / rel).is_file():
                missing.append(rel)
    return missing


def check_active_versions(text: str, required_tokens: list[str]) -> list[str]:
    """Prüft, ob ein aktives Dokument die erwarteten aktuellen Versions-/Entscheidungskennungen nennt."""
    return [tok for tok in required_tokens if tok not in text]


def missing_module_mentions(text: str, module_stems: list[str]) -> list[str]:
    """Meldet öffentliche Framework-Module, die im Handbuchtext nicht genannt werden."""
    return [stem for stem in module_stems if stem not in text]


if __name__ == "__main__":
    unittest.main()
