# SPDX-License-Identifier: MPL-2.0
"""Übernahmewerkzeug der Glide Shell (D95): Kopie, Manifest, Prüfung und Schutz lokaler Änderungen.

Prüft `scripts/pflege/shell_uebernehmen.py` gegen Temporärordner, nie gegen
den Quellbaum: Erstkopie mit Manifest und Lizenztext, Prüfung „aktuell“,
verweigerte Übernahme bei lokaler Änderung, bewusstes Ersetzen, veraltete
Kopie, Entfernen nicht mehr gelieferter Dateien bei Erhalt fremder Dateien,
Schutz eigener Dateien vor neuen Shell-Dateien gleichen Namens und die Sperre
gegen ein Ziel im Glide-Quellbaum. Negative Vertragsfälle: manipulierte Datei,
inkonsistentes Manifest, abweichende Version, fehlende Datei, zusätzliches
Modul, lokal veränderte Quelle, fehlende oder beschädigte Quelle und
unbekannter Commit, jeweils mit eindeutigem Exitcode (1 Abweichung, 2 Konflikt
im Ziel, 3 Quelle unbrauchbar). Die Quellfälle laufen gegen ein temporäres
Git-Repository mit derselben Ordnerstruktur, nie gegen die Arbeitskopie.
Ohne Tk-Import.

Aufruf: python3 -B -m unittest tests/tools/test_shell_uebernahme.py
"""
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.parse

REPO = pathlib.Path(__file__).resolve().parents[2]
WERKZEUG = REPO / "scripts" / "pflege" / "shell_uebernehmen.py"
QUELLE = REPO / "src" / "glide" / "glide_shell"

spec = importlib.util.spec_from_file_location("glide_shell_uebernehmen_pruefling", WERKZEUG)
werkzeug = importlib.util.module_from_spec(spec)
spec.loader.exec_module(werkzeug)


def lauf(*argumente):
    """Ruft das Werkzeug gegen die Arbeitskopie auf; deren Sauberkeit prüfen die Quellfälle getrennt."""
    ausgabe = io.StringIO()
    with contextlib.redirect_stdout(ausgabe):
        try:
            code = werkzeug.main(["--unsauber-erlauben"] + [str(a) for a in argumente])
        except SystemExit as fehler:
            code = fehler.code
    return code, ausgabe.getvalue()


class Uebernahme(unittest.TestCase):
    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="glide-shell-ueb-")
        self.projekt = pathlib.Path(self._temp.name) / "folgeprojekt"
        self.kopie = self.projekt / "glide_shell"

    def tearDown(self):
        self._temp.cleanup()

    def test_erstkopie_mit_manifest_und_pruefung_aktuell(self):
        code, text = lauf(self.projekt)
        self.assertEqual(code, 0, text)
        quelle = sorted([p.name for p in QUELLE.iterdir() if p.suffix in (".py", ".md", ".json")] + ["LICENSE"])
        brand_assets = sorted(
            f"brand_assets/{p.name}"
            for p in (QUELLE / "brand_assets").iterdir()
            if p.suffix in (".svg", ".png")
        )
        self.assertIn("README.md", quelle)
        self.assertIn("README.de.md", quelle)
        self.assertIn("selftest.py", quelle)
        self.assertEqual(
            sorted(p.name for p in self.kopie.iterdir() if p.name != "SHELL_MANIFEST.json"),
            sorted(quelle + ["brand_assets"]),
        )
        manifest = json.loads((self.kopie / "SHELL_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["paket"], "glide_shell")
        self.assertEqual(manifest["shell_version"], werkzeug.shell_version())
        self.assertEqual(manifest["lizenz"], "MPL-2.0")
        self.assertIn(manifest["quelle_unveraendert"], (True, False, None))
        self.assertTrue((self.kopie / "LICENSE").read_text(encoding="utf-8").startswith("Mozilla Public License Version 2.0"))
        self.assertEqual(sorted(manifest["dateien"]), sorted(quelle + brand_assets))
        for name, wert in manifest["dateien"].items():
            self.assertEqual(werkzeug.sha(self.kopie / name), wert, name)
        code, text = lauf("--pruefen", self.projekt)
        self.assertEqual(code, 0, text)
        self.assertNotIn("veraltet", text)
        self.assertIn("motion.py: aktuell", text)

    def test_kopie_ist_ohne_glide_importierbar(self):
        lauf(self.projekt)
        kind = ("import sys; sys.path[:] = [p for p in sys.path if 'src' not in p]; "
                f"sys.path.insert(0, {str(self.projekt)!r}); "
                "import glide_shell, glide_shell.motion as m, glide_shell.window_lifetime; "
                f"assert glide_shell.__file__.startswith({str(self.projekt)!r}); "
                "print(glide_shell.SHELL_VERSION, m.progress(0.06, 120) > 0)")
        ergebnis = subprocess.run([sys.executable, "-B", "-c", kind], capture_output=True, text=True,
                                  cwd=self.projekt, timeout=60)
        self.assertEqual(ergebnis.returncode, 0, ergebnis.stderr)
        self.assertEqual(ergebnis.stdout.split(), [werkzeug.shell_version(), "True"])

    def test_lokale_aenderung_wird_nicht_ueberschrieben(self):
        lauf(self.projekt)
        datei = self.kopie / "motion.py"
        datei.write_text(datei.read_text(encoding="utf-8") + "\n# lokale Anpassung\n", encoding="utf-8")
        code, text = lauf("--pruefen", self.projekt)
        self.assertEqual(code, 1)
        self.assertIn("motion.py: verändert", text)
        code, text = lauf(self.projekt)
        self.assertEqual(code, 2, text)
        self.assertIn("lokale Anpassung", datei.read_text(encoding="utf-8"))
        code, text = lauf("--ersetzen", self.projekt)
        self.assertEqual(code, 0, text)
        self.assertEqual(werkzeug.sha(datei), werkzeug.sha(QUELLE / "motion.py"))

    def test_fremder_ordner_ohne_manifest_bleibt_unberuehrt(self):
        self.kopie.mkdir(parents=True)
        (self.kopie / "eigen.py").write_text("x = 1\n", encoding="utf-8")
        code, text = lauf(self.projekt)
        self.assertEqual(code, 2, text)
        self.assertEqual(sorted(p.name for p in self.kopie.iterdir()), ["eigen.py"])

    def test_veraltete_kopie_wird_aktualisiert_und_alte_dateien_entfernt(self):
        lauf(self.projekt)
        pfad = self.kopie / "SHELL_MANIFEST.json"
        manifest = json.loads(pfad.read_text(encoding="utf-8"))
        # Älterer Stand: motion.py hatte anderen Inhalt, dazu ein inzwischen entfallenes Modul.
        alt = b"# SPDX-License-Identifier: MPL-2.0\n# alte Fassung\n"
        (self.kopie / "motion.py").write_bytes(alt)
        (self.kopie / "entfallen.py").write_bytes(alt)
        (self.kopie / "notizen.txt").write_text("vom Folgeprojekt\n", encoding="utf-8")
        init = self.kopie / "__init__.py"
        init.write_text(init.read_text(encoding="utf-8").replace(werkzeug.shell_version(), "0.0.9"), encoding="utf-8")
        manifest["shell_version"] = "0.0.9"
        manifest["dateien"]["__init__.py"] = werkzeug.sha(init)
        manifest["dateien"]["motion.py"] = werkzeug.sha(self.kopie / "motion.py")
        manifest["dateien"]["entfallen.py"] = werkzeug.sha(self.kopie / "entfallen.py")
        pfad.write_text(json.dumps(manifest), encoding="utf-8")
        code, text = lauf("--pruefen", self.projekt)
        self.assertEqual(code, 1)
        self.assertIn("Kopie 0.0.9", text)
        self.assertIn("motion.py: veraltet", text)
        self.assertIn("entfallen.py: nicht mehr in der Quelle", text)
        code, text = lauf(self.projekt)
        self.assertEqual(code, 0, text)
        self.assertFalse((self.kopie / "entfallen.py").exists())
        self.assertTrue((self.kopie / "notizen.txt").is_file())
        self.assertIn("notizen.txt: bleibt stehen", text)
        self.assertEqual(lauf("--pruefen", self.projekt)[0], 0)

    def test_eigene_datei_mit_neuem_shellnamen_bleibt_geschuetzt(self):
        lauf(self.projekt)
        pfad = self.kopie / "SHELL_MANIFEST.json"
        manifest = json.loads(pfad.read_text(encoding="utf-8"))
        # Älteres Manifest ohne motion.py; das Folgeprojekt hat eine eigene motion.py angelegt.
        del manifest["dateien"]["motion.py"]
        pfad.write_text(json.dumps(manifest), encoding="utf-8")
        datei = self.kopie / "motion.py"
        datei.write_text("# eigenes Modul des Folgeprojekts\n", encoding="utf-8")
        code, text = lauf(self.projekt)
        self.assertEqual(code, 2, text)
        self.assertIn("motion.py: eigene Datei ohne Manifesteintrag", text)
        self.assertEqual(datei.read_text(encoding="utf-8"), "# eigenes Modul des Folgeprojekts\n")
        self.assertNotIn("motion.py", json.loads(pfad.read_text(encoding="utf-8"))["dateien"])
        code, text = lauf("--ersetzen", self.projekt)
        self.assertEqual(code, 0, text)
        self.assertEqual(werkzeug.sha(datei), werkzeug.sha(QUELLE / "motion.py"))

    def test_ziel_im_glide_quellbaum_wird_abgelehnt(self):
        for ziel in (QUELLE.parent, QUELLE, QUELLE / "unter"):
            with self.subTest(ziel=ziel):
                code, _ = lauf(ziel)
                self.assertNotEqual(code, 0)
        self.assertFalse((QUELLE / "SHELL_MANIFEST.json").exists())
        self.assertFalse((QUELLE / "glide_shell").exists())

    def _manifest(self):
        return json.loads((self.kopie / "SHELL_MANIFEST.json").read_text(encoding="utf-8"))

    def _manifest_schreiben(self, daten):
        (self.kopie / "SHELL_MANIFEST.json").write_text(json.dumps(daten), encoding="utf-8")

    def test_inkonsistentes_manifest_wird_erkannt_und_nicht_ueberschrieben(self):
        faelle = {
            "falsches Paket": lambda m: m.update(paket="anderes"),
            "kein SemVer": lambda m: m.update(shell_version="neu"),
            "Pfad im Dateinamen": lambda m: m["dateien"].update({"../host.py": "0" * 64}),
            "kein SHA-256": lambda m: m["dateien"].update({"motion.py": "abc"}),
            "falsche Lizenz": lambda m: m.update(lizenz="MIT"),
            "abweichende Version": lambda m: m.update(shell_version="9.9.9"),
        }
        lauf(self.projekt)
        gut = self._manifest()
        for name, aendern in faelle.items():
            with self.subTest(fall=name):
                daten = json.loads(json.dumps(gut))
                aendern(daten)
                self._manifest_schreiben(daten)
                code, text = lauf("--pruefen", self.projekt)
                self.assertEqual(code, 1, text)
                self.assertIn("SHELL_MANIFEST.json: ungültig", text)
                code, text = lauf(self.projekt)
                self.assertEqual(code, 2, text)
                self.assertEqual(self._manifest(), daten, "verweigerte Übernahme darf nichts schreiben")
        (self.kopie / "SHELL_MANIFEST.json").write_text("{kaputt", encoding="utf-8")
        self.assertEqual(lauf(self.projekt)[0], 2)
        self.assertEqual(lauf("--ersetzen", self.projekt)[0], 0)
        self.assertEqual(lauf("--pruefen", self.projekt)[0], 0)

    def test_fehlende_datei_und_zusaetzliches_modul(self):
        lauf(self.projekt)
        (self.kopie / "text_fit.py").unlink()
        code, text = lauf("--pruefen", self.projekt)
        self.assertEqual(code, 1)
        self.assertIn("text_fit.py: fehlt", text)
        self.assertEqual(lauf(self.projekt)[0], 2)
        lauf("--ersetzen", self.projekt)
        (self.kopie / "fremd.py").write_text("import os\n", encoding="utf-8")
        code, text = lauf("--pruefen", self.projekt)
        self.assertEqual(code, 1)
        self.assertIn("fremd.py: zusätzlich", text)

    def test_update_laesst_hostdateien_ausserhalb_unberuehrt(self):
        (self.projekt / "app.py").parent.mkdir(parents=True, exist_ok=True)
        (self.projekt / "app.py").write_text("# Host\n", encoding="utf-8")
        (self.projekt / "glide_shell_extra.py").write_text("# Host\n", encoding="utf-8")
        vorher = {p.name: p.read_bytes() for p in self.projekt.iterdir() if p.is_file()}
        lauf(self.projekt)
        lauf(self.projekt)
        nachher = {p.name: p.read_bytes() for p in self.projekt.iterdir() if p.is_file()}
        self.assertEqual(vorher, nachher)
        self.assertEqual(sorted(p.name for p in self.projekt.iterdir()), ["app.py", "glide_shell", "glide_shell_extra.py"])

    def test_rollback_stellt_ausgangszustand_bei_abbruch_wieder_her(self):
        lauf(self.projekt)
        datei = self.kopie / "motion.py"
        inhalt_vorher = datei.read_bytes()
        manifest_vorher = (self.kopie / "SHELL_MANIFEST.json").read_bytes()
        host_datei = self.kopie / "host_config.json"
        host_datei.write_text('{"host": true}', encoding="utf-8")

        original_schreiben = werkzeug.schreiben_atomar
        aufrufe = [0]

        def fehlerhaftes_schreiben(ziel, inhalt):
            aufrufe[0] += 1
            if aufrufe[0] >= 3:
                raise OSError("Simulierter I/O-Fehler beim Kopieren")
            return original_schreiben(ziel, inhalt)

        try:
            werkzeug.schreiben_atomar = fehlerhaftes_schreiben
            code, meldungen = werkzeug.uebernehmen(self.kopie, ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback ausgeführt" in m for m in meldungen))
        finally:
            werkzeug.schreiben_atomar = original_schreiben

        self.assertEqual(datei.read_bytes(), inhalt_vorher)
        self.assertEqual((self.kopie / "SHELL_MANIFEST.json").read_bytes(), manifest_vorher)
        self.assertTrue(host_datei.is_file())
        self.assertEqual(host_datei.read_text(encoding="utf-8"), '{"host": true}')

    def test_rollback_entfernt_neu_angelegten_ordner_bei_abbruch(self):
        ziel_neu = self.projekt / "neu_glide_shell"
        self.assertFalse(ziel_neu.exists())

        original_schreiben = werkzeug.schreiben_atomar

        def fehlerhaftes_schreiben(ziel, inhalt):
            raise OSError("Simulierter Plattenfehler")

        try:
            werkzeug.schreiben_atomar = fehlerhaftes_schreiben
            code, meldungen = werkzeug.uebernehmen(ziel_neu, ersetzen=False)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback ausgeführt" in m for m in meldungen))
        finally:
            werkzeug.schreiben_atomar = original_schreiben

        self.assertFalse(ziel_neu.exists(), "Neuer Ordner muss nach fehlgeschlagener Übernahme entfernt werden")

    def test_snapshot_erstellung_fehler_laesst_ziel_unberuehrt(self):
        lauf(self.projekt)
        vorher = {p.name: p.read_bytes() for p in self.kopie.iterdir() if p.is_file()}
        self.assertGreater(len(vorher), 10)

        original_copy2 = shutil.copy2
        aufrufe = [0]

        def fehlerhafter_snapshot(src, dst, **kw):
            aufrufe[0] += 1
            if aufrufe[0] >= 2:
                raise OSError("Simulierter Lese-/Kopierfehler während Snapshot-Erstellung")
            return original_copy2(src, dst, **kw)

        try:
            shutil.copy2 = fehlerhafter_snapshot
            code, meldungen = werkzeug.uebernehmen(self.kopie, ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Sicherung fehlgeschlagen" in m for m in meldungen))
        finally:
            shutil.copy2 = original_copy2

        nachher = {p.name: p.read_bytes() for p in self.kopie.iterdir() if p.is_file()}
        self.assertEqual(sorted(vorher.keys()), sorted(nachher.keys()))
        for name, inhalt in vorher.items():
            self.assertEqual(inhalt, nachher[name], f"Datei {name} wurde trotz Snapshot-Abbruch verändert!")

    def test_symlinks_im_zielordner_werden_verweigert(self):
        self.kopie.mkdir(parents=True)
        link = self.kopie / "link.py"
        try:
            link.symlink_to(QUELLE / "motion.py")
        except OSError:
            self.skipTest("Symlinks auf diesem Dateisystem nicht unterstützt")

        code, text = lauf(self.projekt)
        self.assertEqual(code, 2, text)
        self.assertIn("symbolischer Link", text)

    def test_symlink_als_manifest_oder_modul_wird_als_ungueltig_erkannt(self):
        lauf(self.projekt)
        manifest_pfad = self.kopie / "SHELL_MANIFEST.json"
        manifest_pfad.unlink()
        try:
            manifest_pfad.symlink_to(QUELLE / "README.md")
        except OSError:
            self.skipTest("Symlinks auf diesem Dateisystem nicht unterstützt")

        code, text = lauf("--pruefen", self.projekt)
        self.assertEqual(code, 1, text)
        self.assertIn("symbolischer Link ist unzulässig", text)

    def test_agenten_bootstrap_in_leerem_workspace(self):
        code, text = lauf("--agenten-bootstrap", self.projekt)
        self.assertEqual(code, 0, text)
        self.assertIn("AGENTS.md: angelegt", text)
        self.assertIn("Antigravity/Codex-Skill", text)
        self.assertIn("Claude-Skill", text)

        agents_md = self.projekt / "AGENTS.md"
        self.assertTrue(agents_md.is_file())
        inhalt_agents = agents_md.read_text(encoding="utf-8")
        self.assertIn("KI_ANLEITUNG_NEUE_PROJEKTE.md", inhalt_agents)
        self.assertIn("STARTPROMPT_KI.md", inhalt_agents)
        self.assertIn("DESIGN_RICHTLINIEN.md", inhalt_agents)
        self.assertIn("selftest", inhalt_agents)
        # Sicherstellen: Keine Glide-internen Domänenbegriffe
        self.assertNotIn("D86", inhalt_agents)
        self.assertNotIn("Aufgabenformat", inhalt_agents)

        skill_agents = self.projekt / ".agents" / "skills" / "glide-shell" / "SKILL.md"
        self.assertTrue(skill_agents.is_file())
        self.assertIn("name: glide-shell", skill_agents.read_text(encoding="utf-8"))

        skill_claude = self.projekt / ".claude" / "skills" / "glide-shell" / "SKILL.md"
        self.assertTrue(skill_claude.is_file())
        self.assertIn("name: glide-shell", skill_claude.read_text(encoding="utf-8"))

        design_md = self.kopie / "DESIGN_RICHTLINIEN.md"
        self.assertTrue(design_md.is_file())
        inhalt_design = design_md.read_text(encoding="utf-8")
        self.assertIn("Portabler Designvertrag", inhalt_design)
        self.assertIn("B15", inhalt_design)
        self.assertIn("B11", inhalt_design)

        # Re-Run überschreibt existierende AGENTS.md nicht ohne --ersetzen
        agents_md.write_text("# Eigener Titel\n", encoding="utf-8")
        code, text = lauf("--agenten-bootstrap", self.projekt)
        self.assertEqual(code, 0, text)
        self.assertEqual(agents_md.read_text(encoding="utf-8"), "# Eigener Titel\n")
        self.assertIn("existiert bereits", text)

        # Mit --ersetzen wird auch AGENTS.md aktualisiert
        code, text = lauf("--agenten-bootstrap", "--ersetzen", self.projekt)
        self.assertEqual(code, 0, text)
        self.assertIn("aktualisiert", text)
        self.assertNotEqual(agents_md.read_text(encoding="utf-8"), "# Eigener Titel\n")

    def test_agenten_bootstrap_verschachtelte_struktur_und_link_gueltigkeit(self):
        """Prüft verschachtelte Struktur projekt/src/app/glide_shell und die Gültigkeit aller Links."""
        nested_proj = pathlib.Path(self._temp.name) / "nested_project"
        nested_proj.mkdir(parents=True)
        (nested_proj / "pyproject.toml").write_text("[project]\nname='nested'\n", encoding="utf-8")
        app_dir = nested_proj / "src" / "myapp"
        app_dir.mkdir(parents=True)

        code, text = lauf("--agenten-bootstrap", app_dir)
        self.assertEqual(code, 0, text)

        # 1. Platzierung an der Projektwurzel (nicht in src/myapp!)
        agents_md = nested_proj / "AGENTS.md"
        self.assertTrue(agents_md.is_file(), "AGENTS.md muss an der Projektwurzel liegen")
        self.assertFalse((app_dir / "AGENTS.md").exists(), "AGENTS.md darf nicht in src/myapp liegen")

        skill_agents = nested_proj / ".agents" / "skills" / "glide-shell" / "SKILL.md"
        skill_claude = nested_proj / ".claude" / "skills" / "glide-shell" / "SKILL.md"
        self.assertTrue(skill_agents.is_file())
        self.assertTrue(skill_claude.is_file())

        shell_dir = app_dir / "glide_shell"
        self.assertTrue(shell_dir.is_dir())
        self.assertTrue((shell_dir / "DESIGN_RICHTLINIEN.md").is_file())

        # 2. Automatisierter Linktest für alle generierten Dokumente
        for doc_file in (agents_md, skill_agents, skill_claude):
            doc_text = doc_file.read_text(encoding="utf-8")
            raw_links = re.findall(r'\[(?:[^\]]+)\]\(([^)]+)\)', doc_text)
            self.assertGreater(len(raw_links), 0, f"Keine Links in {doc_file.name} gefunden")
            for link in raw_links:
                if link.startswith("http://") or link.startswith("https://"):
                    continue
                # URL-Decoding für lokale Dateilinks
                decoded_path = urllib.parse.unquote(link)
                target = (doc_file.parent / decoded_path).resolve()
                self.assertTrue(target.is_file(),
                                f"In {doc_file.relative_to(nested_proj)}: Link '{link}' -> '{target}' existiert nicht!")

    def test_agenten_bootstrap_explizite_projekt_root(self):
        """Prüft explizite Vorgabe von --projekt-root / --project-root und Ablehnung im Glide-Quellbaum."""
        custom_root = pathlib.Path(self._temp.name) / "custom_root"
        custom_root.mkdir()
        target_shell = pathlib.Path(self._temp.name) / "irgendwo" / "tief" / "glide_shell"

        code, text = lauf("--agenten-bootstrap", "--projekt-root", custom_root, target_shell)
        self.assertEqual(code, 0, text)
        self.assertTrue((custom_root / "AGENTS.md").is_file())
        self.assertTrue((custom_root / ".agents" / "skills" / "glide-shell" / "SKILL.md").is_file())
        self.assertTrue((target_shell / "SHELL_MANIFEST.json").is_file())

        # Ablehnung wenn projekt-root im Glide-Quellbaum liegt
        code, text = lauf("--agenten-bootstrap", "--projekt-root", QUELLE, target_shell)
        self.assertEqual(code, 2, text)
        self.assertIn("Projektwurzel unzulässig", text)

    def test_agenten_bootstrap_pfade_mit_leerzeichen_und_unicode(self):
        """Prüft Pfade mit Leerzeichen und Sonderzeichen/Unicode."""
        space_proj = pathlib.Path(self._temp.name) / "Mein Projekt 2026 🚀"
        app_dir = space_proj / "src" / "Haupt App"
        app_dir.mkdir(parents=True)

        code, text = lauf("--agenten-bootstrap", app_dir)
        self.assertEqual(code, 0, text)

        agents_md = space_proj / "AGENTS.md"
        self.assertTrue(agents_md.is_file())
        skill_file = space_proj / ".agents" / "skills" / "glide-shell" / "SKILL.md"
        self.assertTrue(skill_file.is_file())

        for doc_file in (agents_md, skill_file):
            doc_text = doc_file.read_text(encoding="utf-8")
            raw_links = re.findall(r'\[(?:[^\]]+)\]\(([^)]+)\)', doc_text)
            for link in raw_links:
                if link.startswith("http"):
                    continue
                decoded = urllib.parse.unquote(link)
                target = (doc_file.parent / decoded).resolve()
                self.assertTrue(target.is_file(), f"Ungültiger Link '{link}' in {doc_file}")

    def test_agenten_bootstrap_transaktions_rollback_bei_fehler(self):
        """Simuliert Fehler beim Schreiben von Agentendateien und beweist vollständigen Rollback."""
        proj = pathlib.Path(self._temp.name) / "fail_proj"
        shell_target = proj / "glide_shell"

        original_schreiben = werkzeug.schreiben_atomar
        aufrufe = [0]

        def fehler_beim_zweiten_skill(ziel, inhalt):
            # Erlaube Schreiben der Shell-Dateien
            if ".claude" in str(ziel):
                raise OSError("Künstlicher Plattenfehler beim Schreiben des Claude-Skills")
            return original_schreiben(ziel, inhalt)

        try:
            werkzeug.schreiben_atomar = fehler_beim_zweiten_skill
            code, meldungen = werkzeug.uebernehmen(shell_target, agenten_bootstrap=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback ausgeführt" in m for m in meldungen))
        finally:
            werkzeug.schreiben_atomar = original_schreiben

        # Verifikation: Vollständiger Rollback – keine halben Agentenordner oder Shell-Reste
        self.assertFalse((proj / "AGENTS.md").exists(), "AGENTS.md muss nach Rollback entfernt sein")
        self.assertFalse((proj / ".agents").exists(), ".agents muss nach Rollback entfernt sein")
        self.assertFalse((proj / ".claude").exists(), ".claude muss nach Rollback entfernt sein")
        self.assertFalse(shell_target.exists(), "glide_shell muss nach Rollback entfernt sein")

    def test_agenten_bootstrap_pruefen_konsistenz(self):
        """Prüft --pruefen zusammen mit --agenten-bootstrap und den genauen Statuswerten."""
        lauf("--agenten-bootstrap", self.projekt)
        code, text = lauf("--pruefen", "--agenten-bootstrap", self.projekt)
        self.assertEqual(code, 0, text)
        self.assertIn("Agenten-Bootstrap", text)
        self.assertIn("AGENTS.md: korrekt verwaltet", text)
        self.assertIn(".agents/skills/glide-shell/SKILL.md: korrekt verwaltet", text)

        # Gültig angepasste Datei wird als "gültig angepasst" und Exitcode 0 akzeptiert
        skill_file = self.projekt / ".agents" / "skills" / "glide-shell" / "SKILL.md"
        custom_skill = (
            "---\n"
            "name: glide-shell\n"
            "description: Eigene angepasste Skill-Beschreibung.\n"
            "---\n\n"
            "# Angepasster Skill\n"
            f"- Anleitung: [KI_ANLEITUNG_NEUE_PROJEKTE.md]({werkzeug._rel_url(self.kopie / 'KI_ANLEITUNG_NEUE_PROJEKTE.md', skill_file.parent)})\n"
            "Nutzung von glide_shell im Projekt.\n"
        )
        skill_file.write_text(custom_skill, encoding="utf-8")
        code, text = lauf("--pruefen", "--agenten-bootstrap", self.projekt)
        self.assertEqual(code, 0, text)
        self.assertIn(".agents/skills/glide-shell/SKILL.md: gültig angepasst", text)

        # Beschädigtes YAML-Frontmatter wird als "beschädigt" erkannt (Exitcode 1)
        skill_file.write_text("# Kein Frontmatter\nNutzung von glide_shell.\n", encoding="utf-8")
        code, text = lauf("--pruefen", "--agenten-bootstrap", self.projekt)
        self.assertEqual(code, 1, text)
        self.assertIn(".agents/skills/glide-shell/SKILL.md: beschädigt", text)

        # Toter Dokumentlink wird als "veraltet" erkannt (Exitcode 1)
        skill_file.write_text(
            "---\nname: glide-shell\ndescription: Test.\n---\n[Toter Link](nicht_vorhanden.md)\nglide_shell.\n",
            encoding="utf-8"
        )
        code, text = lauf("--pruefen", "--agenten-bootstrap", self.projekt)
        self.assertEqual(code, 1, text)
        self.assertIn(".agents/skills/glide-shell/SKILL.md: veraltet", text)

        # Löschen von AGENTS.md macht --pruefen rot ("nicht vorhanden")
        (self.projekt / "AGENTS.md").unlink()
        code, text = lauf("--pruefen", "--agenten-bootstrap", self.projekt)
        self.assertEqual(code, 1, text)
        self.assertIn("AGENTS.md: nicht vorhanden", text)

    def test_fehlinjektion_zehn_szenarien_und_rollback_verifikation(self):
        """Simuliert die geforderten 10 Fehlerzustände und beweist vollständige oder erkannte Rollbacks."""
        # 1. Fehler beim Schreiben der ersten Agentendatei (AGENTS.md)
        ziel_1 = self.projekt / "sub1"
        ziel_1.mkdir(parents=True)
        orig_schreiben = werkzeug.schreiben_atomar
        def fail_agents(z, c):
            if z.name == "AGENTS.md":
                raise IOError("Fehler 1: AGENTS.md blockiert")
            return orig_schreiben(z, c)
        try:
            werkzeug.schreiben_atomar = fail_agents
            code, msgs = werkzeug.uebernehmen(ziel_1 / "glide_shell", agenten_bootstrap=True, ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback ausgeführt" in m for m in msgs))
            self.assertFalse((ziel_1 / "AGENTS.md").exists())
            self.assertFalse((ziel_1 / ".agents").exists())
        finally:
            werkzeug.schreiben_atomar = orig_schreiben

        # 2. Fehler beim Schreiben des zweiten Skills (.claude/skills/.../SKILL.md)
        ziel_2 = self.projekt / "sub2"
        ziel_2.mkdir(parents=True)
        def fail_claude(z, c):
            if ".claude" in str(z):
                raise IOError("Fehler 2: Claude-Skill blockiert")
            return orig_schreiben(z, c)
        try:
            werkzeug.schreiben_atomar = fail_claude
            code, msgs = werkzeug.uebernehmen(ziel_2 / "glide_shell", agenten_bootstrap=True, ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback ausgeführt" in m for m in msgs))
            self.assertFalse((ziel_2 / "AGENTS.md").exists())
            self.assertFalse((ziel_2 / ".agents").exists())
            self.assertFalse((ziel_2 / ".claude").exists())
        finally:
            werkzeug.schreiben_atomar = orig_schreiben

        # 3. Fehler während Snapshot-Erstellung (mit agenten_bootstrap)
        ziel_3 = self.projekt / "sub3"
        ziel_3.mkdir(parents=True)
        orig_copy2 = shutil.copy2
        def fail_copy(s, d, **kw):
            raise OSError("Fehler 3: Snapshot Lesefehler")
        try:
            werkzeug.uebernehmen(ziel_3 / "glide_shell", agenten_bootstrap=True)
            shutil.copy2 = fail_copy
            code, msgs = werkzeug.uebernehmen(ziel_3 / "glide_shell", agenten_bootstrap=True, ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Sicherung fehlgeschlagen" in m for m in msgs))
        finally:
            shutil.copy2 = orig_copy2

        # 4. Fehler mitten während der Shell-Kopie (nach 5 Dateien)
        ziel_4 = self.projekt / "sub4"
        ziel_4.mkdir(parents=True)
        counts = [0]
        def fail_mid_copy(z, c):
            counts[0] += 1
            if counts[0] >= 5 and z.name.endswith(".py"):
                raise OSError("Fehler 4: Plattenabbruch mitten im Shell-Kopieren")
            return orig_schreiben(z, c)
        try:
            werkzeug.schreiben_atomar = fail_mid_copy
            code, msgs = werkzeug.uebernehmen(ziel_4 / "glide_shell", agenten_bootstrap=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback ausgeführt" in m for m in msgs))
            self.assertFalse((ziel_4 / "glide_shell").exists())
        finally:
            werkzeug.schreiben_atomar = orig_schreiben

        # 5. Fehler beim Zurückschreiben einer gesicherten Datei -> unvollständiger Rollback gemeldet!
        ziel_5 = self.projekt / "sub5"
        ziel_5.mkdir(parents=True)
        werkzeug.uebernehmen(ziel_5 / "glide_shell")
        phase = [0]
        def fail_rollback_restore(s, d, **kw):
            if phase[0] == 2 and str(ziel_5) in str(d):
                raise OSError("Fehler 5: Wiederherstellung im Rollback blockiert")
            return orig_copy2(s, d, **kw)
        try:
            def fail_both(z, c):
                phase[0] = 2  # Mutation abgebrochen, Rollback beginnt
                raise IOError("Kopierabbruch")
            werkzeug.schreiben_atomar = fail_both
            shutil.copy2 = fail_rollback_restore
            code, msgs = werkzeug.uebernehmen(ziel_5 / "glide_shell", ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback unvollständig" in m for m in msgs), f"Unerwartete Meldung: {msgs}")
            self.assertFalse(any("Rollback ausgeführt (Zustand vollständig wiederhergestellt)" in m for m in msgs))
        finally:
            werkzeug.schreiben_atomar = orig_schreiben
            shutil.copy2 = orig_copy2

        # 6. Fehler beim Entfernen neu angelegter Dateien während Rollback -> Rollback unvollständig!
        ziel_6 = self.projekt / "sub6"
        ziel_6.mkdir(parents=True)
        werkzeug.uebernehmen(ziel_6 / "glide_shell")
        orig_unlink = pathlib.Path.unlink
        phase_6 = [0]
        def fail_unlink(p, missing_ok=False):
            if phase_6[0] == 2 and p.name == "extra_temp.py":
                raise OSError("Fehler 6: Unlink blockiert")
            return orig_unlink(p, missing_ok=missing_ok)
        try:
            def fail_write(z, c):
                (ziel_6 / "glide_shell" / "extra_temp.py").write_text("# neu\n", encoding="utf-8")
                phase_6[0] = 2
                raise IOError("Abbruch")
            werkzeug.schreiben_atomar = fail_write
            pathlib.Path.unlink = fail_unlink
            code, msgs = werkzeug.uebernehmen(ziel_6 / "glide_shell", ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback unvollständig" in m for m in msgs))
        finally:
            werkzeug.schreiben_atomar = orig_schreiben
            pathlib.Path.unlink = orig_unlink

        # 7. Fehler beim Aufräumen erstellter Ordner
        tx = werkzeug.BootstrapTransaction(self.projekt, self.projekt / "glide_shell")
        tx.dirs_created = [self.projekt / ".nonexistent_dir_dummy"]
        errors = tx.rollback()
        self.assertIsInstance(errors, list)

        # 8. Unzulässige Zugriffsrechte / Verzeichnis als Zieldatei
        ziel_8 = self.projekt / "sub8"
        ziel_8.mkdir(parents=True)
        (ziel_8 / "AGENTS.md").mkdir()
        code, msgs = werkzeug.uebernehmen(ziel_8 / "glide_shell", agenten_bootstrap=True)
        self.assertEqual(code, werkzeug.VERWEIGERT)
        self.assertTrue(any("Verzeichnis (Dateityp unzulässig)" in m for m in msgs))

        # 9. Unterbrochene Dateisystemoperation: Broken replace in schreiben_atomar
        ziel_9 = self.projekt / "sub9"
        ziel_9.mkdir(parents=True)
        orig_replace = os.replace
        def fail_replace(src, dst):
            raise OSError("Fehler 9: Dateisystemunterbrechung bei os.replace")
        try:
            os.replace = fail_replace
            code, msgs = werkzeug.uebernehmen(ziel_9 / "glide_shell")
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback ausgeführt" in m for m in msgs))
        finally:
            os.replace = orig_replace

        # 10. Teilweise beschädigte Sicherung (Integritätsprüfung erkennt Hash-Mismatch nach Rollback)
        ziel_10 = self.projekt / "sub10"
        ziel_10.mkdir(parents=True)
        werkzeug.uebernehmen(ziel_10 / "glide_shell")
        phase_10 = [1]
        def corrupt_copy2(s, d, **kw):
            orig_copy2(s, d, **kw)
            if phase_10[0] == 2 and pathlib.Path(d).name == "motion.py":
                pathlib.Path(d).write_bytes(b"corrupt payload")
        try:
            shutil.copy2 = corrupt_copy2
            def fail_mutation(z, c):
                if z.name == "selftest.py":
                    phase_10[0] = 2
                    raise IOError("Abbruch")
                return orig_schreiben(z, c)
            werkzeug.schreiben_atomar = fail_mutation
            code, msgs = werkzeug.uebernehmen(ziel_10 / "glide_shell", ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback unvollständig" in m for m in msgs))
            self.assertTrue(any("weicht nach Wiederherstellung ab" in m for m in msgs))
        finally:
            shutil.copy2 = orig_copy2
            werkzeug.schreiben_atomar = orig_schreiben

    def test_symlink_und_pfad_schutz_im_bootstrap(self):
        """Verifiziert Symlink-Schutz und Pfadtraversierungsabwehr im Agenten-Bootstrap."""
        sub = self.projekt / "symlink_safety_test"
        sub.mkdir(parents=True)
        agents_target = sub / "AGENTS.md"

        # 1. Externer Symlink auf Datei außerhalb des Projekts muss vor Mutation abgewiesen werden
        outside_file = self.projekt / "outside_secret.txt"
        outside_file.write_text("sensibler Inhalt", encoding="utf-8")
        try:
            agents_target.symlink_to(outside_file)
        except OSError:
            self.skipTest("Symlinks auf diesem Dateisystem nicht unterstützt")

        code, msgs = werkzeug.uebernehmen(sub / "glide_shell", agenten_bootstrap=True)
        self.assertEqual(code, werkzeug.VERWEIGERT)
        self.assertTrue(any("externes Ziel außerhalb des Projekts" in m for m in msgs))
        self.assertEqual(outside_file.read_text(encoding="utf-8"), "sensibler Inhalt")

        # 2. Interner Symlink auf projektinterne Datei
        internal_file = sub / "my_custom_agents.md"
        internal_file.write_text("# Interne Vorlage\n", encoding="utf-8")
        agents_target.unlink()
        agents_target.symlink_to(internal_file.name)

        # 2a. Ohne --ersetzen: Vorhandener interner Symlink bleibt unberührt
        code, msgs = werkzeug.uebernehmen(sub / "glide_shell", agenten_bootstrap=True, ersetzen=False)
        self.assertEqual(code, 0)
        self.assertTrue(agents_target.is_symlink())
        self.assertEqual(os.readlink(agents_target), internal_file.name)
        self.assertEqual(internal_file.read_text(encoding="utf-8"), "# Interne Vorlage\n")

        # 2b. Mit --ersetzen: Symlink wird ersetzt
        code, msgs = werkzeug.uebernehmen(sub / "glide_shell", agenten_bootstrap=True, ersetzen=True)
        self.assertEqual(code, 0)
        self.assertFalse(agents_target.is_symlink())
        self.assertTrue(agents_target.is_file())
        self.assertIn("Glide Shell", agents_target.read_text(encoding="utf-8"))
        self.assertEqual(internal_file.read_text(encoding="utf-8"), "# Interne Vorlage\n")

        # 2c. Rollback stellt bestehenden internen Symlink wieder her
        agents_target.unlink()
        agents_target.symlink_to(internal_file.name)
        orig_schreiben = werkzeug.schreiben_atomar
        phase_sym = [1]
        def fail_at_skill(z, c):
            if phase_sym[0] == 1 and ".claude" in str(z):
                phase_sym[0] = 2  # Ab jetzt darf Rollback wieder ungestört schreiben
                raise IOError("Abbruch")
            return orig_schreiben(z, c)
        try:
            werkzeug.schreiben_atomar = fail_at_skill
            code, msgs = werkzeug.uebernehmen(sub / "glide_shell", agenten_bootstrap=True, ersetzen=True)
            self.assertEqual(code, werkzeug.ABWEICHUNG)
            self.assertTrue(any("Rollback ausgeführt" in m for m in msgs))
            self.assertTrue(agents_target.is_symlink(), "Symlink muss nach Rollback wieder ein Symlink sein")
            self.assertEqual(os.readlink(agents_target), internal_file.name)
        finally:
            werkzeug.schreiben_atomar = orig_schreiben

    def test_pfade_mit_leerzeichen_klammern_und_unicode(self):
        """Prüft Projektpfade mit Leerzeichen, Klammern und Unicode wie 'Mein Projekt 2026/Haupt App (v2)'."""
        complex_proj = pathlib.Path(self._temp.name) / "Mein Projekt 2026" / "Haupt App (v2)"
        complex_proj.mkdir(parents=True)
        (complex_proj / "pyproject.toml").write_text("[project]\nname='complex'\n", encoding="utf-8")

        code, text = lauf("--agenten-bootstrap", complex_proj)
        self.assertEqual(code, 0, text)

        agents_md = complex_proj / "AGENTS.md"
        self.assertTrue(agents_md.is_file())
        inhalt = agents_md.read_text(encoding="utf-8")

        self.assertIn("KI_ANLEITUNG_NEUE_PROJEKTE.md", inhalt)
        self.assertIn("python3 -m glide_shell.selftest", inhalt)

        code, text = lauf("--pruefen", "--agenten-bootstrap", complex_proj)
        self.assertEqual(code, 0, text)
        self.assertIn("AGENTS.md: korrekt verwaltet", text)

    def test_manifest_integritaet_und_lokale_abweichung_synchron(self):
        """Wenn eine Datei lokal geändert wird, darf sie nicht als 'aktuell' maskiert werden."""
        lauf(self.projekt)
        manifest_pfad = self.kopie / "SHELL_MANIFEST.json"
        manifest = json.loads(manifest_pfad.read_text(encoding="utf-8"))
        # Simuliere alten Manifest-Hash für motion.py (z.B. Stand 0.6.1)
        alter_hash = "a" * 64
        manifest["dateien"]["motion.py"] = alter_hash
        manifest_pfad.write_text(json.dumps(manifest), encoding="utf-8")

        # motion.py auf der Festplatte entspricht der Quelle, weicht aber vom Manifest ab!
        self.assertEqual(werkzeug.sha(self.kopie / "motion.py"), werkzeug.quelldateien()["motion.py"])
        self.assertNotEqual(werkzeug.sha(self.kopie / "motion.py"), alter_hash)

        # pruefen() muss "verändert" melden und darf es NICHT als "aktuell" maskieren
        manifest_res, zeilen = werkzeug.pruefen(self.kopie)
        zeilen_dict = dict(zeilen)
        self.assertEqual(zeilen_dict.get("motion.py"), "verändert")

        # Auch lokale_abweichungen() und _verweigern() müssen übereinstimmen
        abw = werkzeug.lokale_abweichungen(self.kopie, manifest)
        self.assertIn(("motion.py", "verändert"), abw)

        code, text = lauf("--pruefen", self.projekt)
        self.assertEqual(code, 1)
        self.assertIn("motion.py: verändert", text)

    def test_fehlendes_manifest_in_pruefen(self):
        """pruefen() meldet ein fehlendes Manifest explizit als 'fehlt'."""
        self.kopie.mkdir(parents=True)
        (self.kopie / "motion.py").write_text("x = 1\n", encoding="utf-8")
        manifest_res, zeilen = werkzeug.pruefen(self.kopie)
        self.assertIsNone(manifest_res)
        zeilen_dict = dict(zeilen)
        self.assertEqual(zeilen_dict.get("SHELL_MANIFEST.json"), "fehlt")

    def test_datei_ohne_manifesteintrag_in_pruefen(self):
        """Eine Datei, die in der Quelle existiert, aber im Manifest fehlt, meldet 'ohne Manifesteintrag'."""
        lauf(self.projekt)
        manifest_pfad = self.kopie / "SHELL_MANIFEST.json"
        manifest = json.loads(manifest_pfad.read_text(encoding="utf-8"))
        # Entferne motion.py aus dem Manifest, Datei bleibt aber auf Festplatte vorhanden
        del manifest["dateien"]["motion.py"]
        manifest_pfad.write_text(json.dumps(manifest), encoding="utf-8")

        _m, zeilen = werkzeug.pruefen(self.kopie)
        zeilen_dict = dict(zeilen)
        self.assertEqual(zeilen_dict.get("motion.py"), "ohne Manifesteintrag")

    def test_standalone_bootstrap_agenten_transaktions_rollback(self):
        """bootstrap_agenten() führt bei Schreibfehlern vollständigen atomaren Rollback aus."""
        proj = pathlib.Path(self._temp.name) / "standalone_test_proj"
        proj.mkdir()
        (proj / "AGENTS.md").write_text("# Vorheriger Bestand\n", encoding="utf-8")

        original_schreiben = werkzeug.schreiben_atomar
        def fehler_schreiben(ziel, inhalt):
            if "glide-shell/SKILL.md" in str(ziel).replace("\\", "/"):
                raise IOError("Festplatte voll (Testsimulation)")
            return original_schreiben(ziel, inhalt)

        import unittest.mock
        with unittest.mock.patch.object(werkzeug, "schreiben_atomar", side_effect=fehler_schreiben):
            with self.assertRaises(RuntimeError) as ctx:
                werkzeug.bootstrap_agenten(proj, self.kopie, ersetzen=True)
            self.assertIn("Festplatte voll", str(ctx.exception))
            self.assertIn("Rollback erfolgreich ausgeführt", str(ctx.exception))

        # AGENTS.md muss unverändert ihren alten Inhalt haben
        self.assertEqual((proj / "AGENTS.md").read_text(encoding="utf-8"), "# Vorheriger Bestand\n")
        # .agents und .claude Ordner müssen entfernt sein
        self.assertFalse((proj / ".agents").exists())
        self.assertFalse((proj / ".claude").exists())

    def test_bootstrap_kommandos_posix_und_powershell(self):
        """generiere_bootstrap_inhalte erzeugt sichere Kommandos für POSIX und PowerShell mit Stop bei Fehler."""
        complex_proj = pathlib.Path(self._temp.name) / "Firma & Co" / "Projekt $VAR (2026)"
        shell_dir = complex_proj / "app" / "unter ordner $VAR" / "glide_shell"
        shell_dir.mkdir(parents=True)
        for name in ("KI_ANLEITUNG_NEUE_PROJEKTE.md", "AI_GUIDE_NEW_PROJECTS.md",
                     "STARTPROMPT_KI.md", "DESIGN_RICHTLINIEN.md", "SHELL_MANIFEST.json"):
            (shell_dir / name).write_text("# Test\n", encoding="utf-8")

        inhalt_agents, inhalt_skill_agents, inhalt_skill_claude = werkzeug.generiere_bootstrap_inhalte(complex_proj, shell_dir)
        # POSIX enthält shlex.quote mit Single Quotes, keine ungequotete Variablenexpansion
        self.assertIn("cd 'app/unter ordner $VAR' && python3 -m glide_shell.selftest", inhalt_agents)
        # PowerShell verwendet Set-Location -LiteralPath mit -ErrorAction Stop
        self.assertIn("Set-Location -LiteralPath 'app/unter ordner $VAR' -ErrorAction Stop; python -m glide_shell.selftest", inhalt_agents)
        self.assertNotIn('cd "app/unter ordner $VAR" &&', inhalt_agents)
        self.assertNotIn("cd -LiteralPath", inhalt_agents)
        # Überprüfe, dass Claude- und Agents-Skill synchron generiert werden
        self.assertIn("Set-Location -LiteralPath 'app/unter ordner $VAR' -ErrorAction Stop;", inhalt_skill_claude)
        self.assertIn("Set-Location -LiteralPath 'app/unter ordner $VAR' -ErrorAction Stop;", inhalt_skill_agents)

    def test_bootstrap_kommandos_sonderzeichen_matrix(self):
        """Prüft diverse Pfadmuster: Leerzeichen, Umlaute, Variablen, Subshells, einfache/doppelte Quotes, Klammern."""
        pfad_varianten = [
            "einfach/pfad",
            "ordner mit leerzeichen/unterordner",
            "pröjëkt/äöü €/ordner",
            "app/$VARIABLE/pfad",
            "app/$(subshell)/pfad",
            "app/O'Connor's/ordner",
            "app/version (v2.0)/unterordner",
            "tief/verschachtelt/eins/zwei/drei/ordner",
        ]
        if os.name != "nt":
            pfad_varianten.append('app/"doppelte_quotes"/ordner')
        base = pathlib.Path(self._temp.name) / "matrix_test"
        base.mkdir(parents=True, exist_ok=True)

        for rel in pfad_varianten:
            proj = base / "proj"
            shell = proj / rel / "glide_shell"
            shell.mkdir(parents=True, exist_ok=True)
            for name in ("KI_ANLEITUNG_NEUE_PROJEKTE.md", "AI_GUIDE_NEW_PROJECTS.md",
                         "STARTPROMPT_KI.md", "DESIGN_RICHTLINIEN.md", "SHELL_MANIFEST.json"):
                (shell / name).write_text("# Test\n", encoding="utf-8")

            agents, _, _ = werkzeug.generiere_bootstrap_inhalte(proj, shell)
            # PowerShell muss immer Set-Location -LiteralPath mit -ErrorAction Stop enthalten
            self.assertIn("Set-Location -LiteralPath", agents)
            self.assertIn("-ErrorAction Stop; python -m glide_shell.selftest", agents)
            # POSIX muss cd mit && enthalten
            self.assertIn(" && python3 -m glide_shell.selftest", agents)

    def test_posix_bootstrap_befehlsausfuehrung(self):
        """Führt den erzeugten POSIX-Befehl unter bash/zsh tatsächlich aus und prüft Abbruch bei fehlendem Ordner."""
        if os.name == "nt":
            self.skipTest("POSIX-Befehlsausführung unter Windows übersprungen (wird durch dedizierten PowerShell-Test geprüft)")
        proj = pathlib.Path(self._temp.name) / "exec_proj"
        shell = proj / "sub ordner mit leerzeichen" / "glide_shell"
        shell.mkdir(parents=True)
        for name in ("KI_ANLEITUNG_NEUE_PROJEKTE.md", "AI_GUIDE_NEW_PROJECTS.md",
                     "STARTPROMPT_KI.md", "DESIGN_RICHTLINIEN.md", "SHELL_MANIFEST.json"):
            (shell / name).write_text("# Test\n", encoding="utf-8")

        agents, _, _ = werkzeug.generiere_bootstrap_inhalte(proj, shell)

        # Extrahiere das exakte POSIX-Kommando aus den Backticks
        posix_cmd = [part for part in agents.split("`") if "python3 -m glide_shell.selftest" in part][0]
        cd_teil = posix_cmd.split("python3")[0]  # z. B. "cd 'sub ordner mit leerzeichen' && "

        shells = [s for s in ("bash", "zsh") if shutil.which(s)]
        self.assertTrue(len(shells) > 0, "Mindestens eine POSIX-Shell muss verfügbar sein")

        marker = shell.parent / "marker_posix.txt"
        for sh in shells:
            if marker.exists():
                marker.unlink()

            # Positivtest: Zielverzeichnis existiert -> zweiter Befehl wird ausgeführt (im Zielordner!)
            cmd_ok = f"{cd_teil} touch '{marker.name}'"
            res_ok = subprocess.run([sh, "-c", cmd_ok], cwd=str(proj), capture_output=True, text=True)
            self.assertEqual(res_ok.returncode, 0, f"{sh} fehlgeschlagen: {res_ok.stderr}")
            self.assertTrue(marker.exists(), f"Marker wurde durch {sh} nicht erzeugt")
            marker.unlink()

            # Negativtest: Verzeichnis fehlt -> Abbruch durch &&, Folgebefehl darf NIE ausgeführt werden!
            cmd_fail = f"cd 'nicht_vorhandenes_verzeichnis_xyz' && touch '{marker.name}'"
            res_fail = subprocess.run([sh, "-c", cmd_fail], cwd=str(proj), capture_output=True, text=True)
            self.assertNotEqual(res_fail.returncode, 0, f"{sh} hätte fehlschlagen müssen")
            self.assertFalse(marker.exists(), f"Folgebefehl wurde trotz fehlerhaftem cd ausgeführt unter {sh}!")

    def test_powershell_erroraction_stop_reproduktion_und_absicherung(self):
        """Verifiziert PowerShell -ErrorAction Stop: Bei fehlendem Ziel bricht die Ausführung sofort ab.

        Prüft unter Windows PowerShell 5.1 und PowerShell 7 (pwsh) die vollständige Pfadmatrix:
        - Gültiges vs. nicht vorhandenes Zielverzeichnis
        - Leerzeichen, Umlaute, einfache/doppelte Quotes, $VARIABLE, $(subshell), Klammern, tiefe Pfade
        - Abbruch durch -ErrorAction Stop ohne Ausführung von Folgebefehlen.
        """
        pwsh_bins = []
        for name in ("powershell.exe", "powershell", "pwsh.exe", "pwsh"):
            p = shutil.which(name)
            if p and p not in pwsh_bins:
                pwsh_bins.append(p)

        if not pwsh_bins:
            if os.environ.get("GLIDE_REQUIRE_PWSH") == "1":
                self.fail("GLIDE_REQUIRE_PWSH=1 ist gesetzt, aber keine PowerShell-Binary (powershell.exe, pwsh) gefunden!")
            # Auf Non-Windows Host ohne pwsh dokumentieren wir die syntaktische Korrektheit
            proj = pathlib.Path(self._temp.name) / "pwsh_dummy"
            shell = proj / "app" / "unterordner" / "glide_shell"
            shell.mkdir(parents=True)
            for name in ("KI_ANLEITUNG_NEUE_PROJEKTE.md", "AI_GUIDE_NEW_PROJECTS.md",
                         "STARTPROMPT_KI.md", "DESIGN_RICHTLINIEN.md", "SHELL_MANIFEST.json"):
                (shell / name).write_text("# Test\n", encoding="utf-8")
            agents, _, _ = werkzeug.generiere_bootstrap_inhalte(proj, shell)
            self.assertIn("Set-Location -LiteralPath 'app/unterordner' -ErrorAction Stop; python -m glide_shell.selftest", agents)
            return

        pfad_matrix = [
            "gueltig/ziel",
            "ordner mit leerzeichen/ziel",
            "pröjëkt/äöü €/ziel",
            "app/$VARIABLE/ziel",
            "app/$(subshell)/ziel",
            "app/O'Connor's/ziel",
            "app/version (v2.0)/ziel",
            "tief/verschachtelt/eins/zwei/drei/ziel",
        ]
        if os.name != "nt":
            pfad_matrix.append('app/"doppelte_quotes"/ziel')

        for pwsh in pwsh_bins:
            # 1. Reproduktion des Altverhaltens: 'cd -LiteralPath "kaputt"; Folgebefehl' führt Folgebefehl aus!
            proj_repro = pathlib.Path(self._temp.name) / f"pwsh_repro_{pathlib.Path(pwsh).stem}"
            proj_repro.mkdir(parents=True, exist_ok=True)
            marker_repro = proj_repro / "marker_repro.txt"
            alt_cmd = f"cd -LiteralPath 'nicht_vorhanden_xyz'; Set-Content -LiteralPath '{marker_repro.name}' -Value 'ausgefuehrt'"
            res_alt = subprocess.run([pwsh, "-NoProfile", "-Command", alt_cmd], cwd=str(proj_repro), capture_output=True, text=False)
            self.assertIsInstance(res_alt.stderr, bytes)
            self.assertTrue(res_alt.stderr, "Fehlerausgabe des Altverhaltens fehlt")
            self.assertTrue(marker_repro.exists(), "Altverhalten ohne -ErrorAction Stop muss Folgebefehl ausführen")
            if marker_repro.exists():
                marker_repro.unlink()

            # 2. Härtung mit Set-Location -LiteralPath '...' -ErrorAction Stop über die gesamte Pfadmatrix
            for rel in pfad_matrix:
                proj_base = pathlib.Path(self._temp.name) / f"pwsh_run_{pathlib.Path(pwsh).stem}"
                proj = proj_base / rel
                shell = proj / "glide_shell"
                shell.mkdir(parents=True, exist_ok=True)
                for name in ("KI_ANLEITUNG_NEUE_PROJEKTE.md", "AI_GUIDE_NEW_PROJECTS.md",
                             "STARTPROMPT_KI.md", "DESIGN_RICHTLINIEN.md", "SHELL_MANIFEST.json"):
                    (shell / name).write_text("# Test\n", encoding="utf-8")

                agents, _, _ = werkzeug.generiere_bootstrap_inhalte(proj_base, shell)
                ps_cmd_full = [part for part in agents.split("`") if "glide_shell.selftest" in part and "Set-Location" in part][0]
                set_loc_part = ps_cmd_full.split("; python")[0]

                # Positivtest: Zielverzeichnis existiert -> Set-Location wechselt erfolgreich, Folgebefehl läuft im Zielverzeichnis
                marker_ok = shell.parent / "marker_ok.txt"
                if marker_ok.exists():
                    marker_ok.unlink()
                cmd_ok = f"{set_loc_part}; Set-Content -LiteralPath '{marker_ok.name}' -Value 'ok'"
                res_ok = subprocess.run([pwsh, "-NoProfile", "-Command", cmd_ok], cwd=str(proj_base), capture_output=True, text=False)
                self.assertIsInstance(res_ok.stderr, bytes)
                self.assertEqual(res_ok.returncode, 0, f"{pwsh} fehlgeschlagen auf {rel}: {res_ok.stderr!r}")
                self.assertTrue(marker_ok.exists(), f"Marker wurde in {shell.parent} nicht erzeugt")
                marker_ok.unlink()

                # Negativtest: Zielverzeichnis fehlt -> Set-Location -ErrorAction Stop bricht sofort mit Fehler ab
                marker_fail = proj_base / "marker_fail.txt"
                if marker_fail.exists():
                    marker_fail.unlink()
                ps_escaped_rel = rel.replace("'", "''")
                bad_set_loc = f"Set-Location -LiteralPath '{ps_escaped_rel}/nicht_vorhanden_unterordner' -ErrorAction Stop"
                cmd_fail = f"{bad_set_loc}; Set-Content -LiteralPath '{marker_fail.name}' -Value 'fail'"
                res_fail = subprocess.run([pwsh, "-NoProfile", "-Command", cmd_fail], cwd=str(proj_base), capture_output=True, text=False)
                self.assertIsInstance(res_fail.stderr, bytes)
                self.assertTrue(res_fail.stderr, f"Fehlerausgabe fehlt bei {rel}")
                self.assertNotEqual(res_fail.returncode, 0, f"{pwsh} hätte abbrechen müssen bei nicht existentem Pfad {rel}")
                self.assertFalse(marker_fail.exists(), f"Folgebefehl wurde trotz fehlerhaftem Pfad ausgeführt unter {pwsh}!")
                self.assertFalse((shell.parent / "marker_fail.txt").exists())


def git(ordner, *argumente):
    return subprocess.run(["git", "-C", str(ordner), "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                           "-c", "commit.gpgsign=false", *argumente], capture_output=True, text=True, check=True)


class Quelle(unittest.TestCase):
    """Quellfälle in einem temporären Git-Repository mit der Struktur von Glide (Exitcode 3)."""

    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="glide-shell-quelle-")
        basis = pathlib.Path(self._temp.name)
        self.repo, self.ziel = basis / "repo", basis / "ziel"
        glide = self.repo / "01_Repository" / "Glide"
        shutil.copytree(QUELLE, glide / "src" / "glide" / "glide_shell", ignore=shutil.ignore_patterns("__pycache__"))
        (glide / "scripts" / "pflege").mkdir(parents=True)
        shutil.copy2(WERKZEUG, glide / "scripts" / "pflege" / WERKZEUG.name)
        shutil.copy2(REPO / "GLIDE_SYSTEM_VERSION", glide / "GLIDE_SYSTEM_VERSION")
        shutil.copy2(REPO.parents[1] / "LICENSE", self.repo / "LICENSE")
        git(self.repo, "init", "-q")
        git(self.repo, "add", ".")
        git(self.repo, "commit", "-q", "-m", "basis")
        self.commit = git(self.repo, "rev-parse", "HEAD").stdout.strip()
        self.shell = glide / "src" / "glide" / "glide_shell"
        self.werkzeug = glide / "scripts" / "pflege" / WERKZEUG.name

    def tearDown(self):
        self._temp.cleanup()

    def aufruf(self, *argumente):
        lauf_ = subprocess.run([sys.executable, "-B", str(self.werkzeug), *map(str, argumente)], capture_output=True,
                               text=True, timeout=60)
        return lauf_.returncode, lauf_.stdout + lauf_.stderr

    def manifest(self):
        return json.loads((self.ziel / "glide_shell" / "SHELL_MANIFEST.json").read_text(encoding="utf-8"))

    def test_saubere_quelle_mit_commit_herkunft(self):
        code, text = self.aufruf(self.ziel)
        self.assertEqual(code, 0, text)
        self.assertEqual(self.manifest()["quell_commit"], self.commit)
        self.assertIs(self.manifest()["quelle_unveraendert"], True)

    def test_lokale_quellaenderung_braucht_zustimmung(self):
        datei = self.shell / "motion.py"
        datei.write_text(datei.read_text(encoding="utf-8") + "\n# lokal\n", encoding="utf-8")
        code, text = self.aufruf(self.ziel)
        self.assertEqual(code, 3, text)
        self.assertIn("lokal verändert", text)
        self.assertFalse((self.ziel / "glide_shell").exists())
        (self.shell / "unversioniert.py").write_text("x = 1\n", encoding="utf-8")
        code, text = self.aufruf(self.ziel)
        self.assertEqual(code, 3, text)
        code, text = self.aufruf("--unsauber-erlauben", self.ziel)
        self.assertEqual(code, 0, text)
        self.assertIs(self.manifest()["quelle_unveraendert"], False)
        self.assertIn("lokale Änderungen", text)

    def test_commit_pin_ist_reproduzierbar_trotz_lokaler_aenderung(self):
        init = self.shell / "__init__.py"
        init.write_text(init.read_text(encoding="utf-8").replace("SHELL_VERSION = \"", "SHELL_VERSION = \"9"), encoding="utf-8")
        (self.shell / "unversioniert.py").write_text("x = 1\n", encoding="utf-8")
        code, text = self.aufruf("--commit", self.commit[:10], self.ziel)
        self.assertEqual(code, 0, text)
        manifest = self.manifest()
        self.assertEqual(manifest["quell_commit"], self.commit)
        self.assertEqual(manifest["shell_version"], werkzeug.shell_version())
        self.assertNotIn("unversioniert.py", manifest["dateien"])
        self.assertIn("LICENSE", manifest["dateien"])
        self.assertEqual(self.aufruf("--pruefen", "--commit", self.commit, self.ziel)[0], 0)

    def test_unbekannter_commit_fehlende_und_beschaedigte_quelle(self):
        self.assertEqual(self.aufruf("--commit", "0" * 40, self.ziel)[0], 3)
        init = self.shell / "__init__.py"
        init.write_text("# ohne Version\n", encoding="utf-8")
        git(self.repo, "commit", "-qam", "kaputt")
        code, text = self.aufruf(self.ziel)
        self.assertEqual(code, 3, text)
        self.assertIn("SHELL_VERSION", text)
        (self.repo / "LICENSE").unlink()
        git(self.repo, "commit", "-qam", "ohne Lizenz")
        code, text = self.aufruf("--commit", "HEAD", self.ziel)
        self.assertEqual(code, 3, text)
        # Die private Quellkopie auslagern, damit der Fehlquellenfall auch mit
        # geerbten schreibgeschützten Windows-Verzeichnisattributen prüfbar ist.
        self.shell.rename(pathlib.Path(self._temp.name) / "ausgelagerte-shell")
        git(self.repo, "commit", "-qam", "ohne Shell")
        code, text = self.aufruf(self.ziel)
        self.assertEqual(code, 3, text)
        self.assertIn("Shell-Quelle fehlt", text)
        self.assertFalse((self.ziel / "glide_shell" / "SHELL_MANIFEST.json").exists())


class BentoNebenDerShell(unittest.TestCase):
    """`--mit-bento` (Shell 0.7.0, Bento 0.3.0): Kopie mit Manifest, Abweichung und Inkompatibilität erkannt."""

    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="glide-bento-ueb-")
        self.projekt = pathlib.Path(self._temp.name) / "folgeprojekt"
        self.bento = self.projekt / "glide_bento"

    def tearDown(self):
        self._temp.cleanup()

    def test_uebernahme_pruefung_und_gegenproben(self):
        code, text = lauf("--mit-bento", self.projekt)
        self.assertEqual(code, 0, text)
        manifest = json.loads((self.bento / "BENTO_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["paket"], "glide_bento")
        self.assertEqual(manifest["shell_min_version"], werkzeug.bento_quelle_lesen()["shell_min"])
        self.assertIn("showcase.py", manifest["dateien"])
        code, text = lauf("--pruefen", "--mit-bento", self.projekt)
        self.assertEqual(code, 0, text)
        with open(self.bento / "grid.py", "a", encoding="utf-8") as datei:
            datei.write("\n# lokal\n")
        code, text = lauf("--pruefen", "--mit-bento", self.projekt)
        self.assertEqual(code, 1, text)
        self.assertIn("grid.py: verändert", text)
        code, text = lauf("--mit-bento", self.projekt)
        self.assertEqual(code, 2, text)
        kopf = self.projekt / "glide_shell" / "__init__.py"
        kopf.write_text(kopf.read_text(encoding="utf-8").replace('SHELL_COMPAT_SINCE = "0.6.2"',
                                                                 'SHELL_COMPAT_SINCE = "9.0.0"'), encoding="utf-8")
        code, text = lauf("--pruefen", "--mit-bento", self.projekt)
        self.assertEqual(code, 1, text)
        self.assertIn("inkompatibel", text)

    def test_inkompatible_kombination_wird_nicht_angelegt(self):
        code, text = lauf(self.projekt)
        self.assertEqual(code, 0, text)
        ok, _ = werkzeug.bento_kompatibel(self.projekt / "glide_shell", "0.7.0")
        self.assertTrue(ok)
        quelle = werkzeug.bento_quelle_lesen()
        quelle["shell_min"] = "9.0.0"
        code, meldungen = werkzeug.bento_uebernehmen(self.projekt / "glide_shell", quelle)
        self.assertEqual(code, werkzeug.QUELLFEHLER, meldungen)
        self.assertFalse(self.bento.exists())


class BentoRollbackFehlerfaelle(unittest.TestCase):
    """Fehlerfall-Rollback für --mit-bento (Case A/B/C und Erhalt der Rückfall-Sicherung)."""

    def setUp(self):
        self._temp = tempfile.TemporaryDirectory(prefix="glide-bento-rb-")
        self.projekt = pathlib.Path(self._temp.name) / "folgeprojekt"
        self.sicherung_basis = pathlib.Path(self._temp.name) / "sicherungen"
        self.shell = self.projekt / "glide_shell"
        self.bento = self.projekt / "glide_bento"
        code, text = lauf("--mit-bento", self.projekt)
        self.assertEqual(code, 0, text)

    def tearDown(self):
        self._temp.cleanup()

    def _bestand(self):
        daten = {}
        for paket in ("glide_shell", "glide_bento"):
            wurzel = self.projekt / paket
            if wurzel.is_dir():
                daten[paket] = {
                    p.relative_to(wurzel).as_posix(): werkzeug.sha(p)
                    for p in sorted(wurzel.rglob("*"))
                    if p.is_file() and "__pycache__" not in p.relative_to(wurzel).parts
                }
        return daten

    def test_case_a_oserror_waehrend_bento_mit_sicherung_stellt_ausgangszustand_wieder_her(self):
        vorher = self._bestand()
        original_bento_lesen = werkzeug.bento_quelle_lesen
        original_bento_schreiben = werkzeug.bento_uebernehmen
        original_schreiben = werkzeug.schreiben_atomar
        schreibvorgaenge = [0]
        erster_name = [None]
        erster_schreibvorgang_ok = [False]
        zweiter_schreibvorgang_erreicht = [False]
        oserror_ausgeloest = [False]
        teilmutation_vor_rollback = [False]

        def geaenderte_bento_quelle(commit=None):
            q = original_bento_lesen(commit)
            erster_name[0] = next(iter(q["dateien"]))
            q["dateien"][erster_name[0]] = q["dateien"][erster_name[0]] + b"\n# R3-Teilmutation\n"
            q["hashes"][erster_name[0]] = werkzeug.sha_bytes(q["dateien"][erster_name[0]])
            return q

        def fehler_bei_zweiter_bento_datei(shell_ordner, quelle, ersetzen=False, geschrieben=None):
            def injiziert(ziel, inhalt):
                schreibvorgaenge[0] += 1
                if schreibvorgaenge[0] == 2:
                    zweiter_schreibvorgang_erreicht[0] = True
                    ziel_erster = self.bento / pathlib.PurePosixPath(erster_name[0])
                    if ziel_erster.is_file() and werkzeug.sha(ziel_erster) != vorher["glide_bento"][erster_name[0]]:
                        teilmutation_vor_rollback[0] = True
                    oserror_ausgeloest[0] = True
                    raise OSError("Simulierter Case-A-Fehler bei zweiter Bento-Datei")
                res = original_schreiben(ziel, inhalt)
                if schreibvorgaenge[0] == 1:
                    erster_schreibvorgang_ok[0] = True
                return res

            werkzeug.schreiben_atomar = injiziert
            try:
                return original_bento_schreiben(shell_ordner, quelle, ersetzen=ersetzen, geschrieben=geschrieben)
            finally:
                werkzeug.schreiben_atomar = original_schreiben

        werkzeug.bento_quelle_lesen = geaenderte_bento_quelle
        werkzeug.bento_uebernehmen = fehler_bei_zweiter_bento_datei
        try:
            code, text = lauf("--mit-bento", "--ersetzen", "--sicherung", self.sicherung_basis, self.projekt)
        finally:
            werkzeug.bento_quelle_lesen = original_bento_lesen
            werkzeug.bento_uebernehmen = original_bento_schreiben

        self.assertNotIn("TypeError", text)
        self.assertNotIn("unexpected keyword argument", text)
        self.assertTrue(erster_schreibvorgang_ok[0], "Erster Bento-Schreibvorgang muss erfolgreich ausgeführt werden")
        self.assertTrue(zweiter_schreibvorgang_erreicht[0], "Zweiter Bento-Schreibvorgang muss erreicht werden")
        self.assertTrue(oserror_ausgeloest[0], "Vorgesehener OSError muss ausgelöst werden")
        self.assertTrue(teilmutation_vor_rollback[0], "Vor dem Rollback muss eine reale Teilmutation vorgelegen haben")
        self.assertNotEqual(code, 0, text)
        self.assertIn("Rollback:", text)
        self.assertEqual(self._bestand(), vorher)

    def test_case_b_neu_angelegte_bento_datei_vor_manifest_update_wird_entfernt(self):
        vorher = self._bestand()
        original_bento_lesen = werkzeug.bento_quelle_lesen
        original_schreiben = werkzeug.schreiben_atomar

        def quelle_mit_neuer_datei(commit=None):
            q = original_bento_lesen(commit)
            q["dateien"]["neu_vor_manifest.py"] = b"# SPDX-License-Identifier: MPL-2.0\nNEW = 1\n"
            q["hashes"]["neu_vor_manifest.py"] = werkzeug.sha_bytes(q["dateien"]["neu_vor_manifest.py"])
            return q

        def fehler_vor_manifest(ziel, inhalt):
            if ziel.name == werkzeug.BENTO_MANIFEST:
                raise OSError("Simulierter Case-B-Fehler vor Manifest-Update")
            return original_schreiben(ziel, inhalt)

        werkzeug.bento_quelle_lesen = quelle_mit_neuer_datei
        werkzeug.schreiben_atomar = fehler_vor_manifest
        try:
            code, text = lauf("--mit-bento", "--ersetzen", "--sicherung", self.sicherung_basis, self.projekt)
        finally:
            werkzeug.bento_quelle_lesen = original_bento_lesen
            werkzeug.schreiben_atomar = original_schreiben

        self.assertNotEqual(code, 0, text)
        self.assertFalse((self.bento / "neu_vor_manifest.py").exists())
        self.assertEqual(self._bestand(), vorher)

    def test_case_c_oserror_ohne_sicherung_fuehrt_automatischen_rollback_vor_cleanup_aus(self):
        vorher = self._bestand()
        original_bento_lesen = werkzeug.bento_quelle_lesen
        original_bento_schreiben = werkzeug.bento_uebernehmen
        original_schreiben = werkzeug.schreiben_atomar
        schreibvorgaenge = [0]
        erster_name = [None]
        erster_schreibvorgang_ok = [False]
        zweiter_schreibvorgang_erreicht = [False]
        oserror_ausgeloest = [False]
        teilmutation_vor_rollback = [False]

        def geaenderte_bento_quelle(commit=None):
            q = original_bento_lesen(commit)
            erster_name[0] = next(iter(q["dateien"]))
            q["dateien"][erster_name[0]] = q["dateien"][erster_name[0]] + b"\n# R3-Case-C-Teilmutation\n"
            q["hashes"][erster_name[0]] = werkzeug.sha_bytes(q["dateien"][erster_name[0]])
            return q

        def fehler_ohne_sicherung(shell_ordner, quelle, ersetzen=False, geschrieben=None):
            def injiziert(ziel, inhalt):
                schreibvorgaenge[0] += 1
                if schreibvorgaenge[0] == 2:
                    zweiter_schreibvorgang_erreicht[0] = True
                    ziel_erster = self.bento / pathlib.PurePosixPath(erster_name[0])
                    if ziel_erster.is_file() and werkzeug.sha(ziel_erster) != vorher["glide_bento"][erster_name[0]]:
                        teilmutation_vor_rollback[0] = True
                    oserror_ausgeloest[0] = True
                    raise OSError("Simulierter Case-C-Fehler ohne --sicherung")
                res = original_schreiben(ziel, inhalt)
                if schreibvorgaenge[0] == 1:
                    erster_schreibvorgang_ok[0] = True
                return res

            werkzeug.schreiben_atomar = injiziert
            try:
                return original_bento_schreiben(shell_ordner, quelle, ersetzen=ersetzen, geschrieben=geschrieben)
            finally:
                werkzeug.schreiben_atomar = original_schreiben

        werkzeug.bento_quelle_lesen = geaenderte_bento_quelle
        werkzeug.bento_uebernehmen = fehler_ohne_sicherung
        try:
            code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        finally:
            werkzeug.bento_quelle_lesen = original_bento_lesen
            werkzeug.bento_uebernehmen = original_bento_schreiben

        self.assertNotIn("TypeError", text)
        self.assertNotIn("unexpected keyword argument", text)
        self.assertTrue(erster_schreibvorgang_ok[0], "Erster Bento-Schreibvorgang muss erfolgreich ausgeführt werden")
        self.assertTrue(zweiter_schreibvorgang_erreicht[0], "Zweiter Bento-Schreibvorgang muss erreicht werden")
        self.assertTrue(oserror_ausgeloest[0], "Vorgesehener OSError muss ausgelöst werden")
        self.assertTrue(teilmutation_vor_rollback[0], "Vor dem Rollback muss eine reale Teilmutation vorgelegen haben")
        self.assertNotEqual(code, 0, text)
        self.assertIn("Rollback:", text)
        self.assertEqual(self._bestand(), vorher)

    def test_rollback_fehler_ohne_sicherung_erhaelt_temporaere_sicherung(self):
        original_bento_schreiben = werkzeug.bento_uebernehmen
        original_zurueck = werkzeug.sicherung_zurueckspielen
        gesicherter_pfad = []
        bento_erreicht = [False]

        def fehler_bento(shell_ordner, quelle, ersetzen=False, geschrieben=None):
            bento_erreicht[0] = True
            raise OSError("Simulierter Bento-Abbruch")

        def fehler_rollback(sicherung, ordner, **_kwargs):
            gesicherter_pfad.append(pathlib.Path(sicherung))
            raise OSError("Simulierter Rollback-Fehler")

        werkzeug.bento_uebernehmen = fehler_bento
        werkzeug.sicherung_zurueckspielen = fehler_rollback
        try:
            code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        finally:
            werkzeug.bento_uebernehmen = original_bento_schreiben
            werkzeug.sicherung_zurueckspielen = original_zurueck

        self.assertTrue(bento_erreicht[0])
        self.assertNotIn("TypeError", text)
        self.assertNotEqual(code, 0, text)
        self.assertEqual(len(gesicherter_pfad), 1)
        try:
            self.assertTrue(gesicherter_pfad[0].is_dir(), "Rückfall-Sicherung muss bei Rollback-Fehler erhalten bleiben")
            treffer = re.search(r"Sicherung bleibt erhalten unter:\s*(.+)", text)
            self.assertIsNotNone(treffer, text)
            gemeldet = pathlib.Path(treffer.group(1).strip())
            self.assertEqual(gemeldet.resolve(), gesicherter_pfad[0].resolve())
        finally:
            shutil.rmtree(gesicherter_pfad[0].parent, ignore_errors=True)

    def test_p1a_explizites_zurueck_erhaelt_nach_backup_angelegte_host_datei(self):
        vorher = self._bestand()
        sicherung = werkzeug.sicherung_anlegen(self.shell, self.sicherung_basis)
        host_notes = self.shell / "host_notes.txt"
        host_notes.write_text("Eigene Host-Notiz nach Backup\n", encoding="utf-8")
        motion = self.shell / "motion.py"
        motion.write_text("# verändert\n", encoding="utf-8")

        code, text = lauf("--zurueck", sicherung, self.projekt)
        self.assertEqual(code, 0, text)
        self.assertTrue(host_notes.is_file(), "Unverwaltete Host-Datei darf bei --zurueck nicht gelöscht werden")
        self.assertEqual(host_notes.read_text(encoding="utf-8"), "Eigene Host-Notiz nach Backup\n")
        self.assertEqual(motion.read_bytes(), (QUELLE / "motion.py").read_bytes())
        self.assertEqual(vorher["glide_shell"]["motion.py"], werkzeug.sha(motion))

    def test_p1a_automatischer_rollback_erhaelt_vorbestehende_host_datei_und_entfernt_vor_manifest_datei(self):
        host_cfg = self.shell / "host_config.json"
        host_cfg.write_text('{"keep": true}\n', encoding="utf-8")
        vorher = self._bestand()

        original_bento_lesen = werkzeug.bento_quelle_lesen
        original_schreiben = werkzeug.schreiben_atomar

        def quelle_mit_neuer_datei(commit=None):
            q = original_bento_lesen(commit)
            q["dateien"]["neu_vor_manifest.py"] = b"# SPDX-License-Identifier: MPL-2.0\nNEW = 1\n"
            q["hashes"]["neu_vor_manifest.py"] = werkzeug.sha_bytes(q["dateien"]["neu_vor_manifest.py"])
            return q

        def fehler_vor_manifest(ziel, inhalt):
            if ziel.name == werkzeug.BENTO_MANIFEST:
                raise OSError("Simulierter Fehler vor Manifest-Update")
            return original_schreiben(ziel, inhalt)

        werkzeug.bento_quelle_lesen = quelle_mit_neuer_datei
        werkzeug.schreiben_atomar = fehler_vor_manifest
        try:
            code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        finally:
            werkzeug.bento_quelle_lesen = original_bento_lesen
            werkzeug.schreiben_atomar = original_schreiben

        self.assertNotEqual(code, 0, text)
        self.assertFalse((self.bento / "neu_vor_manifest.py").exists())
        self.assertTrue(host_cfg.is_file())
        self.assertEqual(self._bestand(), vorher)

    def test_p1b_erstmalige_bento_uebernahme_permissionerror_rollt_shell_zurueck_und_erhaelt_backup(self):
        shell_only = pathlib.Path(self._temp.name) / "shell_only"
        code, text = lauf(shell_only)
        self.assertEqual(code, 0, text)
        shell_dir = shell_only / "glide_shell"
        bento_dir = shell_only / "glide_bento"
        vorher_motion = werkzeug.sha(shell_dir / "motion.py")

        original_uebernehmen = werkzeug.uebernehmen
        original_bento = werkzeug.bento_uebernehmen
        original_rmtree = shutil.rmtree
        gesicherte_temp_ordner = []
        original_mkdtemp = tempfile.mkdtemp

        def tracked_mkdtemp(*args, **kwargs):
            pfad = original_mkdtemp(*args, **kwargs)
            if kwargs.get("prefix") == "glide-framework-rollback-":
                gesicherte_temp_ordner.append(pathlib.Path(pfad).resolve())
            return pfad

        def shell_mutiert(ordner, **kwargs):
            res = original_uebernehmen(ordner, **kwargs)
            (ordner / "motion.py").write_text("# neuere shell\n", encoding="utf-8")
            return res

        def bento_legt_teil_an_und_bricht_ab(shell_ordner, quelle, ersetzen=False, **kwargs):
            bento_dir.mkdir(parents=True, exist_ok=True)
            (bento_dir / "locked.py").write_text("x = 1\n", encoding="utf-8")
            raise OSError("Simulierter Bento-Schreibfehler")

        cleanup_erreicht = False
        permission_error_ausgeloest = False
        bento_dir_aufgeloest = bento_dir.resolve()

        def locked_rmtree(path, *args, **kwargs):
            nonlocal cleanup_erreicht, permission_error_ausgeloest
            if pathlib.Path(path).resolve() == bento_dir_aufgeloest:
                cleanup_erreicht = True
                permission_error_ausgeloest = True
                raise PermissionError("Simulierte Dateisperre in glide_bento")
            return original_rmtree(path, *args, **kwargs)

        tempfile.mkdtemp = tracked_mkdtemp
        werkzeug.uebernehmen = shell_mutiert
        werkzeug.bento_uebernehmen = bento_legt_teil_an_und_bricht_ab
        shutil.rmtree = locked_rmtree
        try:
            code, text = lauf("--mit-bento", "--ersetzen", shell_only)
        finally:
            tempfile.mkdtemp = original_mkdtemp
            werkzeug.uebernehmen = original_uebernehmen
            werkzeug.bento_uebernehmen = original_bento
            shutil.rmtree = original_rmtree

        self.assertTrue(cleanup_erreicht, "Vorgesehener Bento-Cleanup-Pfad muss erreicht worden sein")
        self.assertTrue(permission_error_ausgeloest, "PermissionError muss im Cleanup-Pfad tatsächlich ausgelöst worden sein")
        self.assertNotEqual(code, 0, text)
        self.assertEqual(werkzeug.sha(shell_dir / "motion.py"), vorher_motion, "Shell muss trotz Bento-Cleanup-Fehler zurückgerollt werden")
        self.assertEqual(len(gesicherte_temp_ordner), 1)
        try:
            self.assertTrue(gesicherte_temp_ordner[0].is_dir(), "Automatisches Backup muss bei Cleanup-Fehler erhalten bleiben")
            treffer = re.search(r"Sicherung bleibt erhalten unter:\s*(.+)", text)
            self.assertIsNotNone(treffer, f"Gemeldeter Sicherungspfad fehlt in Ausgabe:\n{text}")
            gemeldeter_pfad = pathlib.Path(treffer.group(1).strip())
            self.assertTrue(gemeldeter_pfad.is_dir(), f"Gemeldeter Sicherungspfad existiert nicht: {gemeldeter_pfad}")
            self.assertEqual(gemeldeter_pfad.resolve().parent, gesicherte_temp_ordner[0].resolve())
            _, s_pakete = werkzeug._sicherung_laden_und_pruefen(gemeldeter_pfad)
            self.assertEqual(s_pakete[werkzeug.PAKET]["dateien"]["motion.py"], vorher_motion)
        finally:
            shutil.rmtree(gesicherte_temp_ordner[0], ignore_errors=True)

    def test_54_uebernehmen_abweichung_ohne_exception_loest_aeusseren_rollback_aus(self):
        vorher = self._bestand()
        original_uebernehmen = werkzeug.uebernehmen

        def inkonsistente_abweichung(ordner, **kwargs):
            (ordner / "motion.py").write_text("# inkonsistenter Rest nach fehlgeschlagenem inneren Rollback\n", encoding="utf-8")
            return werkzeug.ABWEICHUNG, ["Übernahme fehlgeschlagen und Rollback unvollständig"]

        werkzeug.uebernehmen = inkonsistente_abweichung
        try:
            code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        finally:
            werkzeug.uebernehmen = original_uebernehmen

        self.assertNotEqual(code, 0, text)
        self.assertIn("Rollback:", text)
        self.assertEqual(self._bestand(), vorher)

    def test_neuinstallation_shell_und_bento_fehler_entfernt_beide_ordner(self):
        frisch = pathlib.Path(self._temp.name) / "frisch_projekt"
        original_bento = werkzeug.bento_uebernehmen

        def fehler_bento(shell_ordner, quelle, ersetzen=False, **kwargs):
            (frisch / "glide_bento").mkdir(parents=True, exist_ok=True)
            raise OSError("Simulierter Fehler bei Erstinstallation")

        werkzeug.bento_uebernehmen = fehler_bento
        try:
            code, text = lauf("--mit-bento", frisch)
        finally:
            werkzeug.bento_uebernehmen = original_bento

        self.assertNotEqual(code, 0, text)
        self.assertFalse((frisch / "glide_shell").exists())
        self.assertFalse((frisch / "glide_bento").exists())

    def test_l2_vorhandener_symlink_bleibt_bei_fehler_vor_bento_schreibvorgang_erhalten(self):
        extern = pathlib.Path(self._temp.name) / "extern_ziel.py"
        extern.write_text("# externes ziel\n", encoding="utf-8")
        bento_quelle = werkzeug.bento_quelle_lesen()
        erster_name = next(iter(bento_quelle["dateien"]))
        link_pfad = self.projekt / "glide_bento" / erster_name
        link_pfad.unlink()
        try:
            link_pfad.symlink_to(extern)
        except OSError as exc:
            self.skipTest(f"Symlink-Erstellung in dieser Umgebung nicht zulässig: {exc}")

        original_bento = werkzeug.bento_uebernehmen

        def bricht_sofort_ab(shell_ordner, quelle, ersetzen=False, **kwargs):
            raise OSError("Fehler vor erstem Bento-Schreibvorgang")

        werkzeug.bento_uebernehmen = bricht_sofort_ab
        try:
            code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        finally:
            werkzeug.bento_uebernehmen = original_bento

        self.assertNotEqual(code, 0, text)
        self.assertTrue(link_pfad.is_symlink(), "Vorhandener Symlink darf vor Bento-Schreibvorgang nicht gelöscht werden")
        self.assertEqual(os.path.normcase(os.readlink(link_pfad).removeprefix("\\\\?\\")), os.path.normcase(str(extern)))
        self.assertEqual(extern.read_text(encoding="utf-8"), "# externes ziel\n")

    def test_l2_vorhandener_symlink_bleibt_bei_teilmutation_erhalten(self):
        extern = pathlib.Path(self._temp.name) / "extern_teil.py"
        extern.write_text("# externes ziel teilmutation\n", encoding="utf-8")
        bento_quelle = werkzeug.bento_quelle_lesen()
        namen = list(bento_quelle["dateien"])
        link_pfad = self.projekt / "glide_bento" / namen[0]
        link_pfad.unlink()
        try:
            link_pfad.symlink_to(extern)
        except OSError as exc:
            self.skipTest(f"Symlink-Erstellung in dieser Umgebung nicht zulässig: {exc}")

        original_schreiben = werkzeug.schreiben_atomar
        bento_dir_res = (self.projekt / "glide_bento").resolve()
        einmal_ausgeloest = False

        def abbruch_nach_erster_bento_datei(pfad, daten):
            nonlocal einmal_ausgeloest
            if not einmal_ausgeloest and pfad.resolve() == (bento_dir_res / namen[1]):
                einmal_ausgeloest = True
                raise OSError("Simulierter Schreibfehler nach Teilmutation")
            return original_schreiben(pfad, daten)

        werkzeug.schreiben_atomar = abbruch_nach_erster_bento_datei
        try:
            code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        finally:
            werkzeug.schreiben_atomar = original_schreiben

        self.assertNotEqual(code, 0, text)
        self.assertTrue(link_pfad.is_symlink(), "Vorhandener Symlink muss nach Teilmutation wiederhergestellt werden")
        self.assertEqual(os.path.normcase(os.readlink(link_pfad).removeprefix("\\\\?\\")), os.path.normcase(str(extern)))
        self.assertEqual(extern.read_text(encoding="utf-8"), "# externes ziel teilmutation\n")

    def test_l2_beschaedigter_symlink_und_leeres_host_verzeichnis_bleiben_erhalten(self):
        totes_ziel = pathlib.Path(self._temp.name) / "nicht_existent.py"
        toter_link = self.projekt / "glide_bento" / "toter_host_link.py"
        leerer_ordner = self.projekt / "glide_bento" / "host_leer_ordner"
        leerer_ordner.mkdir(exist_ok=True)
        try:
            toter_link.symlink_to(totes_ziel)
        except OSError as exc:
            self.skipTest(f"Symlink-Erstellung in dieser Umgebung nicht zulässig: {exc}")

        original_bento = werkzeug.bento_uebernehmen

        def bento_schreibt_neu_und_scheitert(shell_ordner, quelle, ersetzen=False, geschrieben=None):
            neu = shell_ordner.parent / "glide_bento" / "neu_temp_dir" / "temp_mod.py"
            neu.parent.mkdir(parents=True, exist_ok=True)
            if geschrieben is not None:
                geschrieben.add("neu_temp_dir/temp_mod.py")
            werkzeug.schreiben_atomar(neu, b"# temp\n")
            raise OSError("Simulierter Fehler nach neuem Unterordner")

        werkzeug.bento_uebernehmen = bento_schreibt_neu_und_scheitert
        try:
            code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        finally:
            werkzeug.bento_uebernehmen = original_bento

        self.assertNotEqual(code, 0, text)
        self.assertTrue(toter_link.is_symlink(), "Beschädigter Host-Symlink muss erhalten bleiben")
        self.assertEqual(os.path.normcase(os.readlink(toter_link).removeprefix("\\\\?\\")), os.path.normcase(str(totes_ziel)))
        self.assertTrue(leerer_ordner.is_dir(), "Vorbestehendes leeres Host-Verzeichnis muss erhalten bleiben")
        self.assertFalse((self.projekt / "glide_bento" / "neu_temp_dir").exists(), "Neu angelegter Transaktionsordner muss entfernt werden")

    @unittest.skipUnless(sys.platform == "win32", "Windows-Junction-Test nur auf win32")
    def test_l2_windows_junction_bleibt_bei_zielkonflikt_erhalten(self):
        extern_dir = pathlib.Path(self._temp.name) / "extern_junction_ziel"
        extern_dir.mkdir(exist_ok=True)
        (extern_dir / "keep.txt").write_text("extern\n", encoding="utf-8")
        bento_quelle = werkzeug.bento_quelle_lesen()
        kollision_name = next(n for n in bento_quelle["dateien"] if "/" not in n and n != "__init__.py")
        junction_pfad = self.projekt / "glide_bento" / kollision_name
        if junction_pfad.exists():
            junction_pfad.unlink()
        res = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(junction_pfad), str(extern_dir)],
            capture_output=True, text=True, check=False,
        )
        if res.returncode != 0:
            self.skipTest(f"Junction-Erstellung fehlgeschlagen: {res.stderr or res.stdout}")

        code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        self.assertNotEqual(code, 0, text)
        self.assertTrue(werkzeug._ist_link_oder_reparse(junction_pfad), "Windows-Junction muss bei Zielkonflikt erhalten bleiben")
        self.assertEqual((extern_dir / "keep.txt").read_text(encoding="utf-8"), "extern\n")

    def test_l2_wiederholtes_manuelles_zurueck_mit_host_symlink_und_leeren_ordnern(self):
        extern = pathlib.Path(self._temp.name) / "extern_restore.py"
        extern.write_text("# extern restore\n", encoding="utf-8")
        host_link = self.projekt / "glide_bento" / "host_restore_link.py"
        host_dir = self.projekt / "glide_bento" / "host_restore_leer"
        host_dir.mkdir(exist_ok=True)
        try:
            host_link.symlink_to(extern)
        except OSError as exc:
            self.skipTest(f"Symlink-Erstellung in dieser Umgebung nicht zulässig: {exc}")

        sicherung_basis = pathlib.Path(self._temp.name) / "sicherung_l2"
        sicherung_pfad = werkzeug.sicherung_anlegen(self.projekt / "glide_shell", sicherung_basis)
        (self.projekt / "glide_shell" / "motion.py").write_text("# verändert\n", encoding="utf-8")

        code1, text1 = lauf("--zurueck", sicherung_pfad, self.projekt)
        self.assertEqual(code1, 0, text1)
        code2, text2 = lauf("--zurueck", sicherung_pfad, self.projekt)
        self.assertEqual(code2, 0, text2)
        self.assertTrue(host_link.is_symlink())
        self.assertEqual(os.path.normcase(os.readlink(host_link).removeprefix("\\\\?\\")), os.path.normcase(str(extern)))
        self.assertTrue(host_dir.is_dir())

    def test_l2_kombinierter_agenten_bootstrap_mit_bento_fehler_rollt_alles_zurueck(self):
        vorher_bestand = self._bestand()
        agents_md = self.projekt / "AGENTS.md"
        agents_md.write_text("# Vorheriger Host AGENTS\n", encoding="utf-8")
        original_bento = werkzeug.bento_uebernehmen

        def bento_bricht_ab(shell_ordner, quelle, ersetzen=False, **kwargs):
            raise OSError("Simulierter Bento-Fehler im kombinierten Bootstrap-Lauf")

        werkzeug.bento_uebernehmen = bento_bricht_ab
        try:
            code, text = lauf("--agenten-bootstrap", "--mit-bento", "--ersetzen", "--projekt-root", self.projekt, self.projekt)
        finally:
            werkzeug.bento_uebernehmen = original_bento

        self.assertNotEqual(code, 0, text)
        self.assertEqual(self._bestand(), vorher_bestand, "Shell und Bento müssen vollständig zurückgerollt sein")
        self.assertEqual(agents_md.read_text(encoding="utf-8"), "# Vorheriger Host AGENTS\n")
        self.assertFalse((self.projekt / ".agents" / "skills" / "glide-shell" / "SKILL.md").exists())

    def test_r4_verschachteltes_leeres_host_verzeichnis_in_shell_bleibt_erhalten(self):
        vorher = self._bestand()
        nested_empty = self.shell / "host_state" / "pending"
        nested_empty.mkdir(parents=True, exist_ok=True)
        original_bento = werkzeug.bento_uebernehmen

        def bento_bricht_vor_schreiben_ab(shell_ordner, quelle, ersetzen=False, geschrieben=None):
            raise OSError("Simulierter Bento-Fehler vor Schreiben")

        werkzeug.bento_uebernehmen = bento_bricht_vor_schreiben_ab
        try:
            code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        finally:
            werkzeug.bento_uebernehmen = original_bento

        self.assertNotEqual(code, 0, text)
        self.assertTrue(nested_empty.is_dir(), "Vorbestehendes verschachteltes leeres Host-Verzeichnis muss erhalten bleiben")
        self.assertEqual(self._bestand(), vorher)

    def test_r2_bento_root_als_symlink_wird_abgelehnt_und_externes_ziel_bleibt_intakt(self):
        extern_bento = pathlib.Path(self._temp.name) / "extern_bento_ziel"
        shutil.move(str(self.bento), str(extern_bento))
        try:
            self.bento.symlink_to(extern_bento, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Dir-Symlink-Erstellung in dieser Umgebung nicht zulässig: {exc}")

        extern_vorher = {
            p.relative_to(extern_bento).as_posix(): werkzeug.sha(p)
            for p in sorted(extern_bento.rglob("*"))
            if p.is_file() and "__pycache__" not in p.relative_to(extern_bento).parts
        }
        self.assertGreaterEqual(len(extern_vorher), 20)

        with self.assertRaises(ValueError):
            werkzeug.sicherung_anlegen(self.shell, self.sicherung_basis)
        self.assertFalse(any(self.sicherung_basis.iterdir()) if self.sicherung_basis.exists() else False)

        code_upd, text_upd = lauf("--mit-bento", "--ersetzen", self.projekt)
        self.assertEqual(code_upd, werkzeug.VERWEIGERT, text_upd)
        self.assertTrue(self.bento.is_symlink())
        self.assertEqual(os.path.normcase(os.readlink(self.bento).removeprefix("\\\\?\\")), os.path.normcase(str(extern_bento)))
        extern_nachher = {
            p.relative_to(extern_bento).as_posix(): werkzeug.sha(p)
            for p in sorted(extern_bento.rglob("*"))
            if p.is_file() and "__pycache__" not in p.relative_to(extern_bento).parts
        }
        self.assertEqual(extern_nachher, extern_vorher, "Alle externen Bento-Dateien und Hashes müssen unverändert bleiben")

        # Auch manuelles --zurueck gegen ein gültiges separates Backup darf den verknüpften Root nicht anfassen
        gueltiges_projekt = pathlib.Path(self._temp.name) / "gueltig_fuer_backup"
        code_ok, text_ok = lauf("--mit-bento", gueltiges_projekt)
        self.assertEqual(code_ok, 0, text_ok)
        sicherung = werkzeug.sicherung_anlegen(gueltiges_projekt / "glide_shell", self.sicherung_basis)
        code_zurueck, text_zurueck = lauf("--zurueck", sicherung, self.projekt)
        self.assertEqual(code_zurueck, werkzeug.VERWEIGERT, text_zurueck)
        extern_nach_zurueck = {
            p.relative_to(extern_bento).as_posix(): werkzeug.sha(p)
            for p in sorted(extern_bento.rglob("*"))
            if p.is_file() and "__pycache__" not in p.relative_to(extern_bento).parts
        }
        self.assertEqual(extern_nach_zurueck, extern_vorher)

    def test_r2_shell_root_als_symlink_wird_abgelehnt_vor_mutation(self):
        extern_shell = pathlib.Path(self._temp.name) / "extern_shell_ziel"
        shutil.move(str(self.shell), str(extern_shell))
        try:
            self.shell.symlink_to(extern_shell, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Dir-Symlink-Erstellung in dieser Umgebung nicht zulässig: {exc}")

        extern_vorher = {
            p.relative_to(extern_shell).as_posix(): werkzeug.sha(p)
            for p in sorted(extern_shell.rglob("*"))
            if p.is_file() and "__pycache__" not in p.relative_to(extern_shell).parts
        }
        code1, text1 = lauf("--ersetzen", self.projekt)
        self.assertEqual(code1, werkzeug.VERWEIGERT, text1)
        code2, text2 = lauf("--ersetzen", self.shell)
        self.assertEqual(code2, werkzeug.VERWEIGERT, text2)
        self.assertTrue(self.shell.is_symlink())
        extern_nachher = {
            p.relative_to(extern_shell).as_posix(): werkzeug.sha(p)
            for p in sorted(extern_shell.rglob("*"))
            if p.is_file() and "__pycache__" not in p.relative_to(extern_shell).parts
        }
        self.assertEqual(extern_nachher, extern_vorher)

    @unittest.skipUnless(sys.platform == "win32", "Windows-Junction-Root-Test nur auf win32")
    def test_r2_bento_root_als_windows_junction_wird_abgelehnt(self):
        extern_bento = pathlib.Path(self._temp.name) / "extern_bento_junction"
        shutil.move(str(self.bento), str(extern_bento))
        res = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(self.bento), str(extern_bento)],
            capture_output=True, text=True, check=False,
        )
        if res.returncode != 0:
            self.skipTest(f"Junction-Erstellung fehlgeschlagen: {res.stderr or res.stdout}")

        extern_vorher = {
            p.relative_to(extern_bento).as_posix(): werkzeug.sha(p)
            for p in sorted(extern_bento.rglob("*"))
            if p.is_file() and "__pycache__" not in p.relative_to(extern_bento).parts
        }
        code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        self.assertEqual(code, werkzeug.VERWEIGERT, text)
        self.assertTrue(werkzeug._ist_link_oder_reparse(self.bento))
        extern_nachher = {
            p.relative_to(extern_bento).as_posix(): werkzeug.sha(p)
            for p in sorted(extern_bento.rglob("*"))
            if p.is_file() and "__pycache__" not in p.relative_to(extern_bento).parts
        }
        self.assertEqual(extern_nachher, extern_vorher)

    def test_r2_toter_paket_root_symlink_wird_abgelehnt(self):
        shutil.rmtree(self.bento)
        totes_ziel = pathlib.Path(self._temp.name) / "fehlendes_bento_ziel"
        try:
            self.bento.symlink_to(totes_ziel, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symlink-Erstellung in dieser Umgebung nicht zulässig: {exc}")

        code, text = lauf("--mit-bento", "--ersetzen", self.projekt)
        self.assertEqual(code, werkzeug.VERWEIGERT, text)
        self.assertTrue(self.bento.is_symlink())
        self.assertFalse(totes_ziel.exists())


if __name__ == "__main__":
    unittest.main()
