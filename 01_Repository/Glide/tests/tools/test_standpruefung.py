# SPDX-License-Identifier: MPL-2.0
"""Regressionen für gepflegte Einstiege; kein App-Import, keine Nutzerdaten."""

import unittest
from pathlib import Path
import tempfile
import subprocess
from html.parser import HTMLParser
import re
from urllib.parse import unquote, urlsplit

import standpruefung as stand


class Einstiegspruefung(unittest.TestCase):
    def test_support_guide_links_resolve_to_existing_project_files(self):
        project = stand.REPO.parents[1]
        support = (project / "SUPPORT.md").read_text(encoding="utf-8")
        for target in (
            "README.md",
            "README.de.md",
            "01_Repository/Glide/docs/20_FUNKTIONEN.md",
            ".github/ISSUE_TEMPLATE/fehler.yml",
            ".github/ISSUE_TEMPLATE/",
            "SECURITY.md",
        ):
            with self.subTest(target=target):
                self.assertIn(f"]({target})", support)
                self.assertTrue((project / target).exists(), f"Broken support link: {target}")

    def test_github_government_issue_forms_cover_docs_localization_accessibility(self):
        project = stand.REPO.parents[1]
        forms = {
            "dokumentation.yml": ("Dokumentationsfehler", "Documentation issue"),
            "lokalisierung.yml": ("Lokalisierungsfehler", "Localization issue"),
            "accessibility.yml": ("Barrierefreiheit", "Accessibility"),
        }
        for filename, (german, english) in forms.items():
            with self.subTest(filename=filename):
                path = project / ".github/ISSUE_TEMPLATE" / filename
                self.assertTrue(path.is_file(), f"Fehlendes GitHub-Issueformular: {filename}")
                text = path.read_text(encoding="utf-8")
                self.assertIn(german, text)
                self.assertIn(english, text)
                self.assertIn("body:", text)
                self.assertIn("validations:", text)
                self.assertIn("required:", text)

    def test_active_technical_readme_uses_release_1_0_current_stand(self):
        project = stand.REPO.parents[1]
        readme = (project / "01_Repository/Glide/README.md").read_text(encoding="utf-8")
        # Folgt VERSION statt eines festen Datums, damit jeder Versionswechsel
        # den Kopf mitzieht (1.0.1: 22.11.2026).
        version = (project / "01_Repository/Glide/VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(readme, r"\nStand \d{2}\.\d{2}\.\d{4} · Quellstand " + re.escape(version) + " ·")
        self.assertIn(f"Quellstand Glide {version}", readme)
        self.assertNotIn("Quellstand Glide 3.61.0", readme)
        self.assertNotIn("Stand 17.11.2026", readme)

    def test_public_readmes_keep_mirrored_sections_and_resolve_local_links(self):
        project = stand.REPO.parents[1]
        pages = {
            "README.md": (project / "README.md").read_text(encoding="utf-8"),
            "README.de.md": (project / "README.de.md").read_text(encoding="utf-8"),
        }
        self.assertIn('href="README.de.md">Deutsch</a>', pages["README.md"])
        self.assertIn('href="README.md">English</a>', pages["README.de.md"])
        self.assertFalse((project / "README.en.md").exists())

        section_pairs = (
            ("Warum Glide?", "Why Glide?"),
            ("Ein Blick in Glide", "A look at Glide"),
            ("Was Glide kann", "What Glide does"),
            ("Was Glide bewusst nicht ist", "What Glide is not"),
            ("Herunterladen", "Download"),
            ("Schnellstart und Systemanforderungen", "Quickstart and system requirements"),
            ("Deine Daten", "Your data"),
            ("Projektstruktur", "Project structure"),
            ("Häufige Fragen", "Frequently asked questions"),
            ("Rückmeldung und Mitwirkung", "Feedback and contributions"),
            ("Entwicklung und Qualität", "Development and quality"),
            ("Lizenz", "License"),
        )
        for path, headings in (
            ("README.md", [pair[1] for pair in section_pairs]),
            ("README.de.md", [pair[0] for pair in section_pairs]),
        ):
            actual = re.findall(r"(?m)^## (.+)$", pages[path])
            with self.subTest(path=path):
                self.assertEqual(actual, headings)

        class LinkCollector(HTMLParser):
            def __init__(self):
                super().__init__()
                self.targets = []

            def handle_starttag(self, _tag, attrs):
                for name, value in attrs:
                    if name in ("href", "src") and value:
                        self.targets.append(value)
                    elif name == "srcset" and value:
                        self.targets.extend(candidate.strip().split()[0]
                                            for candidate in value.split(",") if candidate.strip())

        for name, text in pages.items():
            source = re.sub(r"```.*?```", "", text, flags=re.S)
            targets = re.findall(r"\[[^\]]*\]\(([^)]+)\)", source)
            html_links = LinkCollector()
            html_links.feed(source)
            targets.extend(html_links.targets)
            for target in targets:
                target = target.strip().strip("<>").split(' "', 1)[0]
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                resolved = (project / unquote(parsed.path)).resolve()
                with self.subTest(path=name, target=target):
                    self.assertTrue(resolved.exists(), f"Broken local public link: {target}")

    USER_GUIDE_PAGES = (
        "01-getting-started.md", "02-installation.md", "03-tasks-and-lists.md",
        "04-day-planning.md", "05-calendar.md", "06-pages-and-notes.md",
        "07-pinboards.md", "08-pixel-workshop.md", "09-import-and-export.md",
        "10-backups.md", "11-keyboard-shortcuts.md", "12-troubleshooting.md",
    )

    @staticmethod
    def markdown_anchors(text):
        """GitHub-Überschriftenanker samt expliziter HTML-Anker einer Datei."""
        anchors = set(re.findall(r'<a id="([^"]+)"', text))
        seen = {}
        source = re.sub(r"```.*?```", "", text, flags=re.S)
        for heading in re.findall(r"(?m)^#{1,6} (.+?)\s*$", source):
            slug = re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            anchors.add(slug if count == 0 else f"{slug}-{count}")
        return anchors

    def test_english_user_guide_mirrors_german_source_with_resolvable_anchors(self):
        docs = stand.REPO / "docs"
        guide = docs / "user-guide"
        index = (guide / "README.md").read_text(encoding="utf-8")
        listed = list(dict.fromkeys(re.findall(r"\]\((\d\d-[a-z-]+\.md)\)", index)))
        self.assertEqual(listed, list(self.USER_GUIDE_PAGES))
        self.assertEqual(sorted(p.name for p in guide.glob("*.md")),
                         sorted(("README.md",) + self.USER_GUIDE_PAGES))
        german = (docs / "20_FUNKTIONEN.md").read_text(encoding="utf-8")
        self.assertIn("](user-guide/README.md)", german, "Fehlender DE-Verweis auf den englischen Guide")
        project = stand.REPO.parents[1]
        self.assertIn("](01_Repository/Glide/docs/user-guide/README.md)",
                      (project / "README.md").read_text(encoding="utf-8"))
        self.assertIn("](01_Repository/Glide/docs/user-guide/README.md)",
                      (project / "README.de.md").read_text(encoding="utf-8"))
        anchor_cache = {}
        for name in ("README.md",) + self.USER_GUIDE_PAGES:
            path = guide / name
            text = path.read_text(encoding="utf-8")
            with self.subTest(page=name):
                self.assertTrue(text.startswith("# "))
                self.assertIn("Status as of", text)
                self.assertIn("](../20_FUNKTIONEN.md", text, "Englische Seite ohne deutsche Quelle")
                if name != "README.md":
                    self.assertIn("](README.md)", text)
                    self.assertIn("Controlled translation", text)
            source = re.sub(r"```.*?```", "", text, flags=re.S)
            for target in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", source):
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                file_part = unquote(parsed.path)
                resolved = (path.parent / file_part).resolve() if file_part else path
                with self.subTest(page=name, target=target):
                    self.assertTrue(resolved.exists(), f"Totes Linkziel: {target}")
                    if parsed.fragment and resolved.suffix == ".md":
                        if resolved not in anchor_cache:
                            anchor_cache[resolved] = self.markdown_anchors(
                                resolved.read_text(encoding="utf-8"))
                        self.assertIn(unquote(parsed.fragment), anchor_cache[resolved],
                                      f"Fehlender Abschnittsanker: {target}")

    def test_public_readme_uses_dated_authoritative_version_link_without_allowing_stale_or_missing_stands(self):
        for path,target in (("README.md","01_Repository/Glide/VERSION"),
                            ("01_Repository/Glide/README.md","VERSION")):
            link=f"[Technischer Quellstand]({target})\n"
            with self.subTest(path=path):
                current=self.check(path,"# Glide\nStand 08.11.2026\n"+link)
                self.assertEqual(current.fehler,[])
                for text in ("# Glide\n"+link, "# Glide\nStand 08.11.2026\n",
                             "# Glide\nStand 08.11.2026\n[Quelle](other/VERSION)\n",
                             "# Glide\nStand 08.11.2026 · Glide 3.32.2\n"+link):
                    self.assertTrue(any('(R1)' in error for error in self.check(path,text).fehler))
        other=self.check("docs/README.md","# Intern\nStand 08.11.2026\n[Version](VERSION)\n")
        self.assertTrue(any('(R1)' in error for error in other.fehler))

    def test_default_public_readme_accepts_english_status_label(self):
        current=self.check("README.md","# Glide\nStatus as of 08.11.2026 · Glide 3.32.3\n")
        self.assertEqual(current.fehler,[])
        stale=self.check("README.md","# Glide\nStatus as of 08.11.2026 · Glide 3.32.2\n")
        self.assertTrue(any('(R1)' in error for error in stale.fehler))

    def test_public_github_entry_points_are_english_first(self):
        project = stand.REPO.parents[1]
        readme = (project / "README.md").read_text(encoding="utf-8")
        contributing = (project / "CONTRIBUTING.md").read_text(encoding="utf-8")
        security = (project / "SECURITY.md").read_text(encoding="utf-8")
        support = (project / "SUPPORT.md").read_text(encoding="utf-8")
        conduct = (project / "CODE_OF_CONDUCT.md").read_text(encoding="utf-8")
        pr_template = (project / ".github/PULL_REQUEST_TEMPLATE.md").read_text(encoding="utf-8")

        self.assertIn("Plan tasks. Connect ideas.", readme)
        self.assertTrue(contributing.startswith("# Contributing to Glide"))
        self.assertTrue(security.startswith("# Security policy"))
        self.assertLess(support.index("## English"), support.index("## Deutsch"))
        self.assertLess(conduct.index("## English"), conduct.index("## Deutsch"))
        self.assertLess(pr_template.index("## Summary"), pr_template.index("## Changes"))

        for filename, prefix in (
            ("fehler.yml", "name: Report a bug"),
            ("wunsch.yml", "name: Feature request"),
            ("dokumentation.yml", "name: Documentation issue"),
            ("lokalisierung.yml", "name: Localization issue"),
            ("accessibility.yml", "name: Accessibility"),
        ):
            content = (project / ".github/ISSUE_TEMPLATE" / filename).read_text(encoding="utf-8")
            with self.subTest(filename=filename):
                self.assertTrue(content.startswith(prefix))

        bug_form = (project / ".github/ISSUE_TEMPLATE/fehler.yml").read_text(encoding="utf-8")
        localization_form = (project / ".github/ISSUE_TEMPLATE/lokalisierung.yml").read_text(encoding="utf-8")
        self.assertIn("Standalone package / Eigenständiges Paket", bug_form)
        self.assertIn("Python distribution / Python-Fassung", bug_form)
        self.assertIn("Both / Beide", localization_form)

    def check(self, path, text):
        result = stand.Befund("3.32.3", {"DATA_SCHEMA_VERSION": 20}, suiten=58)
        stand.datei_pruefen(result, path, text)
        return result

    def test_live_documents_require_current_version(self):
        for path in stand.GEPFLEGT + ("00_Arbeitsvorbereitung/Glide_Uebergabe.md",
                                      "00_Arbeitsvorbereitung/Glide_Entwicklungsplan.md"):
            with self.subTest(path=path):
                old = self.check(path, "# Arbeitsgrundlage\n\nStand 30.09.2026 · Glide 3.32.2\n")
                self.assertTrue(old.fehler)
                self.assertEqual(old.festgeschrieben, 0)
                current = self.check(path, "# Arbeitsgrundlage\n\nStand 01.10.2026 · Glide 3.32.3\n")
                self.assertEqual(current.fehler, [])

    def test_dated_research_and_old_contract_remain_historical(self):
        for path in ("Recherche_2026-09-30.md", "docs/70_DRAG_UND_PERFORMANCE_3.32.2.md"):
            with self.subTest(path=path):
                result = self.check(path, "# Vertrag 3.32.2\nStand 30.09.2026 · Glide 3.32.2\n"
                                    "`python3 tests/tools/pruefen.py --modus voll --protokoll tests/qa-3.32.2/a`\n")
                self.assertEqual(result.fehler, [])
                self.assertEqual(result.festgeschrieben, 1)

    def test_e07_integration_handoffs_keep_the_frozen_checkpoint_versions(self):
        project = stand.REPO.parents[1]
        for name in ("E07A_STEPS_Integration.md", "E07B_Chess_and_Chains_Integration.md"):
            path = project / "00_Arbeitsvorbereitung/Ecosystem" / name
            with self.subTest(name=name):
                text = path.read_text(encoding="utf-8")
                self.assertIn("Stand 30.11.2026 (E07 freigegeben)", text)
                self.assertIn("Finaler Checkpoint **`75ec9e4f27811ea0`**", text)
                self.assertIn("Glide 1.2.1 (Entwicklungs- und Abnahmestand)", text)
                result = self.check(f"00_Arbeitsvorbereitung/Ecosystem/{name}", text)
                self.assertEqual(result.fehler, [])
                self.assertEqual(result.festgeschrieben, 1)

    def test_package_license_original_is_fixed_but_packaging_docs_are_live(self):
        for prefix in ("", "01_Repository/Glide/"):
            result = self.check(prefix + "packaging/paket/lizenzen/macos/Glide-Lizenzstatus.md",
                                "# Lizenzstatus\nKeine öffentliche Softwarelizenz festgelegt.\n")
            self.assertEqual(result.fehler, [])
            self.assertEqual(result.festgeschrieben, 1)
        current = self.check("packaging/README.md", "# Paketierung\n")
        self.assertTrue(any("(R1)" in error for error in current.fehler))

    def test_current_banner_does_not_hide_stale_title(self):
        result = self.check("docs/05_QA_TESTPLAN.md",
                            "# Prüfplan – Glide 3.30.0\n\nStand 01.10.2026 · Glide 3.32.3\n")
        self.assertTrue(any("(R12)" in f for f in result.fehler))

    def test_old_first_command_inside_code_is_rejected(self):
        result = self.check("README.md", "# Glide\nStand 01.10.2026 · Glide 3.32.3\n\n"
                            "```sh\npython3 -B tests/tools/pruefen.py --modus voll --protokoll\n"
                            "tests/qa-3.30.0/abschluss\n```\n")
        self.assertTrue(any("(R13)" in f for f in result.fehler))

    def test_current_first_command_allows_later_historical_example(self):
        result = self.check("README.md", "# Glide\nStand 01.10.2026 · Glide 3.32.3\n"
                            "`python3 tests/tools/pruefen.py --modus voll --protokoll tests/qa-3.32.3/a`\n"
                            "Historisch: `python3 tests/tools/pruefen.py --modus voll --protokoll tests/qa-3.30.0/a`\n")
        self.assertEqual(result.fehler, [])

    def test_placeholders_and_windows_paths(self):
        for path in ("tests/qa-<Version>/a", "tests\\qa-3.32.3\\a"):
            with self.subTest(path=path):
                result = self.check("README.md", "# Glide\nStand 01.10.2026 · Glide 3.32.3\n"
                                    f"`python3 tests/tools/pruefen.py --modus voll --protokoll {path}`\n")
                self.assertEqual(result.fehler, [])
        old = self.check("README.md", "# Glide\nStand 01.10.2026 · Glide 3.32.3\n"
                         "`python3 tests/tools/pruefen.py --modus voll --protokoll tests\\qa-3.30.0\\a`\n")
        self.assertTrue(any("(R13)" in f for f in old.fehler))

    def test_skill_files_need_no_stand_line_but_keep_r3(self):
        path = ".claude/skills/design-richtlinien/SKILL.md"
        skill = self.check(path, "---\nname: design-richtlinien\ndescription: Gestaltung\n---\n\n"
                                 "# Design Richtlinien\n\nWWDC 2018, Tabelle 1.0 / 0.4\n")
        self.assertEqual(skill.fehler, [])
        self.assertEqual(skill.ohne_stand, 1)
        stale = self.check(path, "# Skill\n\nAktueller Entwicklungsstand: Glide 3.32.2\n")
        self.assertTrue(any("(R3)" in f for f in stale.fehler))
        other = self.check(".claude/skills/design-richtlinien/NOTES.md", "# Notizen\n")
        self.assertTrue(any("(R1)" in f for f in other.fehler))

    def test_historical_banner_still_cannot_claim_current_old_version(self):
        result = self.check("Recherche_2026-09-30.md",
                            "# Recherche\nStand 30.09.2026 · Glide 3.32.2\n"
                            "Aktueller Entwicklungsstand: Glide 3.32.2\n")
        self.assertTrue(any("(R3)" in f for f in result.fehler))

    def test_inventory_keeps_active_documents_and_excludes_dated_snapshots(self):
        with tempfile.TemporaryDirectory(prefix="glide-standregeln-") as folder:
            root = Path(folder)
            active = root / "00_Arbeitsvorbereitung/Glide_Uebergabe.md"
            snapshot = root / "Glide_3.32.3_Zwischenstand_2026-10-01/README.md"
            archived = root / "docs/archiv/README.md"
            for file in (active, snapshot, archived):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("# Prüfdokument\n", encoding="utf-8")
            self.assertEqual(list(stand.dokumente(root)), [active])

    def test_built_packages_are_not_active_docs_but_packaging_sources_are(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            active = root / "packaging/README.md"
            for file in (active, root / "build/macos/Glide.app/Contents/Resources/licenses/Glide-Lizenzstatus.md",
                         root / "01_Repository/Glide/build/windows/Glide/licenses/Glide-Lizenzstatus.md"):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("# Lizenzoriginal\n")
            self.assertEqual(list(stand.dokumente(root)), [active])

    def test_skill_import_examples_are_not_project_documents(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            skill = root / "01_Repository/Glide/skills/glide-to-do"
            active = [skill / "README.md", skill / "references/austauschformat.md"]
            for file in (*active, skill / "assets/beispiele/recherchebericht.md",
                         root / ".claude/skills/design-richtlinien/assets/notiz.md"):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("# Beispiel\n", encoding="utf-8")
            self.assertCountEqual(list(stand.dokumente(root)), active)
            # Auch vom Repository aus gesehen bleiben Beispiele draußen.
            self.assertCountEqual(list(stand.dokumente(root / "01_Repository/Glide")), active)

    def test_python_archive_overview_is_current_but_old_evidence_stays_excluded(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            overview = root / '07_Python-Versionen/Archiv/README.md'
            old = overview.parent / '3.32.2/README.md'
            for file in (overview, old):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text('# Archiv\n\nStand 30.09.2026 · Glide 3.32.2\n', encoding='utf-8')
            self.assertEqual(list(stand.dokumente(root)), [overview])
            self.assertEqual(list(stand.dokumente(root / '07_Python-Versionen')), [overview])
            result = self.check(overview.relative_to(root).as_posix(), overview.read_text(encoding='utf-8'))
            self.assertTrue(any('(R1)' in error for error in result.fehler))

    def test_git_inventory_includes_staged_project_docs_and_preserves_untracked_user_files(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            subprocess.run(['git', 'init', '-q', str(root)], check=True)
            active = root/'docs/current.md';active.parent.mkdir()
            active.write_text('# Aktuelles Projektdokument')
            imported = root/'personal-skills/REFERENCE.md';imported.parent.mkdir()
            imported.write_text('# Unverändertes Nutzermaterial')
            note = root/'Personal design notes.md';note.write_text('# Eigene Notizen')
            before = {path:path.read_bytes() for path in (imported,note)}
            subprocess.run(['git','-C',str(root),'add','docs/current.md'],check=True)
            self.assertEqual(list(stand.dokumente(root)),[active])
            self.assertEqual({path:path.read_bytes() for path in before},before)

    def test_git_inventory_skips_document_deleted_from_working_tree(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            subprocess.run(['git', 'init', '-q', str(root)], check=True)
            deleted = root / 'alter_beleg.md'
            deleted.write_text('# Historisch', encoding='utf-8')
            subprocess.run(['git', '-C', str(root), 'add', deleted.name], check=True)
            deleted.unlink()
            self.assertEqual(list(stand.dokumente(root)), [])

    def test_git_inventory_respects_requested_subdirectory_and_staged_new_document(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            subprocess.run(['git','init','-q',str(root)],check=True)
            top = root/'README.md';top.write_text('# Projekt')
            nested = root/'packaging/README.md';nested.parent.mkdir();nested.write_text('# Paketierung')
            subprocess.run(['git','-C',str(root),'add','README.md','packaging/README.md'],check=True)
            self.assertEqual(list(stand.dokumente(nested.parent)),[nested])
            # Dieser Vertrag prüft den vollständigen Bestand, nicht die
            # plattformabhängige Sortierung von WindowsPath und PosixPath.
            self.assertCountEqual(list(stand.dokumente(root)),[top,nested])

    def test_nested_git_worktrees_have_their_own_documentation_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            active = root / 'docs/current.md'
            active.parent.mkdir();active.write_text('# Aktuell')
            for name, directory in [('worktree', False), ('checkout', True)]:
                nested = root / name;nested.mkdir()
                if directory:
                    (nested / '.git').mkdir()
                else:
                    (nested / '.git').write_text('gitdir: elsewhere')
                (nested / 'README.md').write_text('# Eigener Stand')
            self.assertEqual(list(stand.dokumente(root)), [active])

    def test_module_lists_follow_their_own_folder(self):
        with tempfile.TemporaryDirectory() as ordner:
            wurzel = Path(ordner)
            for name in ("a.py", "b.py", "drawing_prototype.py", "app.pyw"):
                (wurzel / name).write_text("", encoding="utf-8")
            self.assertEqual(stand.modulnamen(wurzel), ["a.py", "b.py"])
        self.assertEqual(stand.fehlende_module("`a.py`", ["a.py", "b.py"]), ["b.py"])
        self.assertEqual(stand.fehlende_module("`Schnellstart.pyw`", ["glide_start.py"]), [])

    def test_current_paragraph_names_current_source(self):
        kopf = "# Glide\nStand 01.10.2026 · Glide 3.32.3\n"
        for zeile in ("**Aktuell 29.09.2026:** Quelle 3.32.2, Python 3.31.0.",
                      "> **Projektstatus:** lokaler Prüfkandidat **3.32.2**, Format 20.",
                      "- **Aktueller Quellkandidat 3.32.2:** neue Funktionen."):
            with self.subTest(zeile=zeile):
                self.assertTrue(any("(R15)" in f for f in self.check("README.md", kopf + zeile + "\n").fehler))
        gut = self.check("README.md", kopf + "**Aktuell 01.10.2026:** Quelle 3.32.3, Python/Showcase 3.32.2. "
                                             "Damals Quelle 3.32.2.\n**Stand 29.09.2026:** Quelle 3.32.2.\n")
        self.assertEqual(gut.fehler, [])
        beleg = self.check("tests/qa-3.32.2/lauf/README.md", "# Lauf\n**Aktuell:** Quelle 3.32.2.\n")
        self.assertFalse(any("(R15)" in f for f in beleg.fehler))

    def test_other_format_counters_are_not_read_as_task_format(self):
        ok = self.check("README.md", "# Glide\nStand 01.10.2026 · Glide 3.32.3 · Aufgabenformat 20 · "
                                     "Austauschformat 2 · Checkpoint-Format 2\n")
        self.assertFalse(any("(R6)" in f for f in ok.fehler), ok.fehler)
        for text in ("Checkpoint-Format 2", "Austausch-Format 2"):
            self.assertEqual(stand.FORMATSTUFE.findall(text), [])
        # Veraltete Aufgabenformatangaben werden weiterhin erkannt, auch hyphenisiert.
        for text in ("Aufgabenformat 15", "Datenformat 13", "Format 20", "Aufgaben-Format 15"):
            self.assertTrue(stand.FORMATSTUFE.findall(text), text)
        alt = self.check("README.md", "# Glide\nStand 01.10.2026 · Glide 3.32.3 · Aufgabenformat 15 · "
                                      "Checkpoint-Format 2\n")
        self.assertTrue(any("(R6)" in f for f in alt.fehler), alt.fehler)

    def test_current_stand_line_uses_actual_suite_count(self):
        old = self.check("tests/README.md",
                         "# Prüfungen\nStand 01.10.2026 · Glide 3.32.3 · 55 Suiten\n")
        self.assertTrue(any("(R14)" in f for f in old.fehler))
        current = self.check("tests/README.md",
                             "# Prüfungen\nStand 01.10.2026 · Glide 3.32.3 · 58 Integrationssuiten\n"
                             "Historischer Lauf 3.32.2: 57 Suiten.\n")
        self.assertEqual(current.fehler, [])
        self.assertGreater(stand.suite_anzahl(), 0)


class Komponentenstand(unittest.TestCase):
    AKTUELL = {"Glide-System": "1.141.1", "Glide Shell": "0.22.1", "Glide Bento": "0.11.0"}

    def test_r16_meldet_alte_komponentenstaende_neben_aktueller_app_version(self):
        satz = "Stand 20.12.2026 · Glide 1.4.0 · Glide-System V1.132.0 · Shell 0.17.0 · Bento 0.8.0"
        fehler = stand.komponentenfehler(satz, self.AKTUELL)
        self.assertEqual(len(fehler), 3, fehler)

    def test_r16_erlaubt_aktuelle_staende_und_den_vermerkten_inhaltsstand(self):
        aktuell = "Stand 20.12.2026 · Glide 1.4.0 · Glide-System V1.141.1 · Shell 0.22.1 · Bento 0.11.0 (Mindest-Shell 0.19.1)"
        self.assertEqual(stand.komponentenfehler(aktuell, self.AKTUELL), [])
        damals = ("Stand 20.12.2026 · Glide 1.4.0 · Inhaltsstand damals (12.12.2026): "
                  "Glide 1.3.1, Glide-System V1.132.0 · Shell 0.17.0 · Bento 0.8.0")
        self.assertEqual(stand.komponentenfehler(damals, self.AKTUELL), [])

    def test_beleg_mit_marke_zaehlt_nicht_als_standzeile(self):
        text = ("# Titel\n\nStand 20.12.2026 · Glide 1.4.0 · Aufgabenformat 27\n\n"
                "Stand 12.12.2026 · Glide 1.3.1 · Glide-System V1.132.0 <!-- historisch -->\n")
        befund = stand.Befund("1.4.0", {}, None, self.AKTUELL)
        stand.datei_pruefen(befund, "Pruefling.md", text)
        self.assertEqual(befund.fehler, [])
        ohne = text.replace(" <!-- historisch -->", "")
        befund = stand.Befund("1.4.0", {}, None, self.AKTUELL)
        stand.datei_pruefen(befund, "Pruefling.md", ohne)
        self.assertTrue(any("(R2)" in f for f in befund.fehler), befund.fehler)

    def test_die_ablage_nennt_keine_gemischten_staende(self):
        befund = stand.lauf([stand.REPO.parents[1]], (stand.REPO / "VERSION").read_text().strip())
        gemischt = [f for f in befund.fehler if "(R16)" in f]
        self.assertEqual(gemischt, [])


if __name__ == "__main__":
    unittest.main()
