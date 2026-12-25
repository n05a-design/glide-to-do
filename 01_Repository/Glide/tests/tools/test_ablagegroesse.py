# SPDX-License-Identifier: MPL-2.0
"""Regeln der Ablagegröße; ohne Git, ohne App-Import, ohne Nutzerdaten."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import ablagegroesse as ablage

Q = ablage.QUELLBAUM
MB = 1024 * 1024


def regeln(*eintraege, aktuell=None):
    return [(regel, pfad) for regel, pfad, _ in ablage.befunde(eintraege, aktuell)]


def nachweis(version, datei="README.md"):
    return Q + f"tests/qa-{version}/lauf_2026-10-03/{datei}"


def releaseplanung(version):
    return Q + f"tests/fixtures/beispiele/glide_releaseplanung_{version}.glidebackup"


def archivdatei(version):
    return f"07_Python-Versionen/Archiv/Glide-Aufgaben-und-Listen_v{version}.pyw"


class Ablagegroesse(unittest.TestCase):
    def test_explicitly_protected_first_release_evidence_is_kept_without_waiving_other_rules(self):
        old = nachweis("3.50.0")
        reference = releaseplanung("3.50.0")
        newer = [(nachweis(f"3.50.{n}"), 4096) for n in range(1, 9)]
        self.assertEqual(regeln((old, 4096), (reference, MB), *newer, aktuell="3.50.8"),
                         [("Archivalter", nachweis("3.50.1"))])
        self.assertIn(("Dateigröße", old), regeln((old, 51 * MB), *newer, aktuell="3.50.8"))
        image = nachweis("3.50.0", "fenster/a.png")
        self.assertIn(("Fensterbilder", image), regeln((image, MB), *newer, aktuell="3.50.8"))

    def test_archive_copies_of_data_files_are_rejected(self):
        for pfad in (Q + "tests/fixtures/showcase/archiv/Glide-Showcase_App_3.33.6_vor_3.33.7.glideapp",
                     Q + "tests/fixtures/beispiele/archiv/glide_rundgang_3.33.6_vor_3.33.7.glidebackup",
                     "05_Probelisten_Testdaten/Showcase/archiv/Glide-Showcase_vor_Abgleich_2026-10-03.glidetemplates",
                     "05_Probelisten_Testdaten/Showcase/Archiv/Glide-Showcase.glidebackup"):
            with self.subTest(pfad=pfad):
                self.assertEqual(regeln((pfad, 2 * MB)), [("Archivkopie", pfad)])

    def test_current_data_files_stay_allowed(self):
        erlaubt = [(Q + "tests/fixtures/showcase/Glide-Showcase_App.glideapp", 36 * MB),
                   ("05_Probelisten_Testdaten/Showcase/Glide-Showcase.glidebackup", 31 * MB),
                   (Q + "tests/fixtures/beispiele/glide_beispieldaten.glidebackup", MB),
                   ("05_Probelisten_Testdaten/Showcase/archiv/README_3.33.0_vor_3.33.1.md", 4096)]
        self.assertEqual(regeln(*erlaubt, aktuell="3.33.6"), [])

    def test_archives_and_evidence_keep_only_the_seven_newest_versions(self):
        versionen = [f"3.33.{n}" for n in range(8)]          # 3.33.0 … 3.33.7
        eintraege = [(nachweis(v), 4096) for v in versionen]
        eintraege += [(releaseplanung(v), MB) for v in versionen]
        eintraege += [(archivdatei(v), MB) for v in versionen[:-1]]
        funde = regeln(*eintraege, aktuell="3.33.7")
        self.assertEqual(sorted(funde), sorted([("Archivalter", nachweis("3.33.0")),
                                                ("Archivalter", releaseplanung("3.33.0")),
                                                ("Archivalter", archivdatei("3.33.0"))]))

    def test_current_version_counts_before_anything_exists_for_it(self):
        eintraege = [(nachweis(f"3.33.{n}"), 4096) for n in range(7)]   # 3.33.0 … 3.33.6
        self.assertEqual(regeln(*eintraege, aktuell="3.33.6"), [])
        self.assertEqual(regeln(*eintraege, aktuell="3.33.7"), [("Archivalter", nachweis("3.33.0"))])

    def test_format_evidence_and_tempo_fixture_stay_outside_the_window(self):
        eintraege = [(pfad, MB) for pfad in sorted(ablage.DAUERHAFT)]
        eintraege.append((releaseplanung("3.22.0"), MB))
        eintraege += [(releaseplanung(f"3.33.{n}"), MB) for n in range(7)]
        self.assertIn(releaseplanung("3.30.0"), ablage.DAUERHAFT)
        self.assertEqual(regeln(*eintraege, aktuell="3.33.6"), [("Archivalter", releaseplanung("3.22.0"))])

    def test_fetch_remnants_are_rejected(self):
        pfad = Q + "tests/fixtures/showcase/Glide-Showcase_App.glideapp.fetch"
        self.assertIn(("Fehlrest", pfad), regeln((pfad, 36 * MB)))

    def test_window_screenshots_after_3_33_6_are_rejected(self):
        neu = Q + "tests/qa-3.33.7/heute_2026-10-03/vollpruefung/fenster/01_start.png"
        spaeter = Q + "tests/qa-3.33.8/x/vollpruefung_2/fenster/sub/02.png"
        self.assertEqual(regeln((neu, MB), (spaeter, MB), aktuell="3.33.8"),
                         [("Fensterbilder", neu), ("Fensterbilder", spaeter)])

    def test_window_screenshots_only_in_the_three_newest_versions(self):
        bilder = [(nachweis(f"3.33.{n}", "vollpruefung/fenster/01.png"), MB) for n in range(4, 7)]
        self.assertEqual(regeln(*bilder, aktuell="3.33.6"), [])
        self.assertEqual(regeln(*bilder, aktuell="3.33.7"),
                         [("Fensterbilder", nachweis("3.33.4", "vollpruefung/fenster/01.png"))])

    def test_other_image_folders_follow_the_age_limit(self):
        """`fensterbilder/` und `screenshots/` unterliegen nur der Altersgrenze, nicht dem Verbot."""
        bilder = [(nachweis(f"3.33.{n}", ordner + "/a.png"), MB)
                  for n in range(17, 21) for ordner in ("fensterbilder", "voll/screenshots")]
        self.assertEqual(regeln(*bilder, aktuell="3.33.20"),
                         [("Fensterbilder", nachweis("3.33.17", "fensterbilder/a.png")),
                          ("Fensterbilder", nachweis("3.33.17", "voll/screenshots/a.png"))])

    def test_other_evidence_stays_allowed(self):
        erlaubt = [(Q + "tests/qa-3.33.6/heute_2026-10-02/vollpruefung/fenster/01_start.png", MB),
                   (Q + "tests/qa-3.33.6/heute_2026-10-02/vollpruefung/ergebnis.json", 4096),
                   (Q + "tests/qa-3.33.6/ansicht_2026-10-03/ansichten/startseite.png", MB),
                   (Q + "tests/qa-3.33.6/x/fenster.png", MB)]
        self.assertEqual(regeln(*erlaubt, aktuell="3.33.6"), [])

    def test_files_above_github_warning_limit_are_rejected(self):
        pfad = "20_Grafik_Master/riesig.psd"
        self.assertEqual(regeln((pfad, 51 * MB)), [("Dateigröße", pfad)])
        self.assertEqual(regeln((pfad, 50 * MB)), [])

    def test_summary_names_rules_totals_and_remedy(self):
        eintraege = [("a.fetch", MB), ("b.md", MB)]
        eintraege += [(nachweis(f"3.33.{n}"), MB) for n in range(8)]
        text = ablage.zusammenfassung(eintraege, ablage.befunde(eintraege, "3.33.7"))
        self.assertIn("10 versionierte Dateien, 10 MB", text)
        self.assertIn("Fehlrest", text)
        self.assertIn("Archivalter", text)
        self.assertIn("ablage_kuerzen.py", text)

    def test_official_release_1_0_0_counts_as_newest(self):
        # D93: Der Schnitt 3.70.0 → 1.0.0 folgt der Release-Abfolge, nicht der Zahl.
        planung = lambda v: Q + f"tests/fixtures/beispiele/glide_releaseplanung_{v}.glidebackup"
        alt = [f"3.{n}.0" for n in range(64, 71)]
        eintraege = [(planung(v), MB) for v in alt + ["1.0.0"]]
        self.assertEqual(regeln(*eintraege, aktuell="1.0.0"), [("Archivalter", planung("3.64.0"))])
        self.assertIn("1.0.0", ablage.neueste_versionen(eintraege, "1.0.0"))
        # Spätere Releases verdrängen weiter die ältesten Entwicklungsstände.
        spaeter = eintraege + [(planung("1.0.1"), MB), (planung("1.1.0"), MB)]
        self.assertEqual(sorted(p for _r, p in regeln(*spaeter, aktuell="1.1.0")),
                         sorted(planung(v) for v in ("3.64.0", "3.65.0", "3.66.0")))
        # Dauerhafte und geschützte Referenzen bleiben geschützt.
        geschuetzt = [(planung("3.30.0"), MB), (planung("3.50.7"), MB)]
        self.assertEqual(regeln(*geschuetzt, *eintraege[1:], aktuell="1.0.0"), [])

    def test_marketing_assets_require_versioned_folders_and_archive(self):
        erlaubt = [
            (Q + "assets/marketing/README.md", 4096),
            (Q + "assets/marketing/1.4/glide-1.4-tag-de-dark.webp", MB),
            (Q + "assets/marketing/1.4/github-social-preview-en.png", MB),
            (Q + "assets/marketing/Archiv/README.md", 4096),
            (Q + "assets/marketing/Archiv/1.0/glide-1.0-heute.png", MB),
            (Q + "assets/marketing/Archiv/1.0/github-social-preview.png", MB),
        ]
        self.assertEqual(regeln(*erlaubt, aktuell="1.4.1"), [])
        fehler = [
            Q + "assets/marketing/glide-1.0-heute.png",
            Q + "assets/marketing/github-social-preview.png",
            Q + "assets/marketing/1.0/glide-1.0-heute.png",
            Q + "assets/marketing/1.4/glide-1.0-heute.png",
            Q + "assets/marketing/1.4/alt-heute.png",
            Q + "assets/marketing/1.4/github-social-preview.png",
            Q + "assets/marketing/Archiv/old.png",
            Q + "assets/marketing/Archiv/alt/old.png",
            Q + "assets/marketing/sonstiges/banner.png",
        ]
        for pfad in fehler:
            with self.subTest(pfad=pfad):
                self.assertEqual(regeln((pfad, MB), aktuell="1.4.1"), [("Marketingablage", pfad)])

    def test_graphics_and_prep_directories_reject_loose_legacy_files(self):
        erlaubt = [
            ("20_Grafik_Master/01_Logo/svg/Logo_Glide-01.svg", 4096),
            ("20_Grafik_Master/01_Logo/Exporte/Logo_Glide-01.png", 4096),
            ("20_Grafik_Master/01_Logo/Archiv/Logo_D62_2026-11-05/2026-Glide-Logo.ai", MB),
            ("20_Grafik_Master/01_Logo/Archiv/Logo_D62_2026-11-05/Exporte/2026-Glide-Logo-in-App.png", 4096),
            ("00_Arbeitsvorbereitung/Archiv_Owner_Referenzmaterial/Nachweise_2026-11-27/Glide_UX01_Gelb_24_dark.png", 4096),
        ]
        self.assertEqual(regeln(*erlaubt, aktuell="1.4.1"), [])
        fehler = [
            "20_Grafik_Master/01_Logo/old.svg",
            "20_Grafik_Master/01_Logo/Exporte/2026-Glide-Logo-in-App.png",
            "00_Arbeitsvorbereitung/loose.png",
        ]
        for pfad in fehler:
            with self.subTest(pfad=pfad):
                self.assertEqual(regeln((pfad, 4096), aktuell="1.4.1"), [("Grafikablage", pfad)])


    def test_d124_versteckte_altstaende(self):
        for pfad in (
            ablage.MARKETINGBEREICH + "Archiv/1.0/DE/GLIDE-1.4-Tag.png",
            ablage.MARKETINGBEREICH + "1.4/Glide-1.0-Tag.png",
            ablage.MARKETINGBEREICH + "Archiv/1.4/banner.png",
            ablage.LOGO_BEREICH + "Exporte/alt/2026-glide-logo.png",
            "00_Arbeitsvorbereitung/.Bild.ICO",
        ):
            with self.subTest(pfad=pfad):
                self.assertTrue(regeln((pfad, MB), aktuell="1.4.1"))

    def test_marketing_uebergang(self):
        bild = (ablage.MARKETINGBEREICH + "1.4/glide-1.4-tag-de-dark.webp", MB)
        for version in ("1.4.2", "1.4.3", "1.4.3-rc.1"):
            self.assertEqual(regeln(bild, aktuell=version), [])
        for version in ("1.5.0", "2.0.0"):
            self.assertTrue(regeln(bild, aktuell=version))
            self.assertEqual(ablage.befunde([bild], version, marketinglinie="1.4"), [])
            neu = (ablage.MARKETINGBEREICH + version[:-2] + f"/glide-{version[:-2]}-neu.webp", MB)
            self.assertTrue(ablage.befunde([bild, neu], version, marketinglinie="1.4"))
            alt = (bild[0].replace("marketing/", "marketing/Archiv/"), MB)
            self.assertEqual(ablage.befunde([alt, neu], version, marketinglinie=version[:-2]), [])

    def test_marketing_readme_fuehrt_genau_eine_linie(self):
        with TemporaryDirectory() as tmp:
            ordner = Path(tmp)
            readme = ordner / "README.md"
            marke = "<!-- D124: 1.4 -->\n"
            readme.write_text(marke + "[Linie](1.4/)", encoding="utf-8")
            self.assertEqual(ablage.aktive_marketinglinie(ordner), "1.4")
            for text in ("", marke + "[Linie](1.5/)", marke * 2 + "[Linie](1.4/)"):
                readme.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    ablage.aktive_marketinglinie(ordner)

    def test_aufnahmeziele(self):
        import projektseite_aufnahmen as aufnahme

        with TemporaryDirectory() as tmp:
            repo = Path(tmp).resolve() / "Glide"
            marketing = repo / "assets/marketing"
            marketing.mkdir(parents=True)
            (repo / "VERSION").write_text("1.4.1", encoding="utf-8")
            (marketing / "README.md").write_text("<!-- D124: 1.4 -->\n[Linie](1.4/)", encoding="utf-8")
            with patch.object(aufnahme, "REPO", repo), patch.object(aufnahme.sys, "platform", "linux"):
                extern = Path(tmp).resolve() / "Bilder mit Leerzeichen"
                self.assertEqual(aufnahme.pruefe_ausgabe(extern, [("Übersicht",)]), extern)
                aktiv = marketing / "1.4"
                aktiv.mkdir()
                self.assertEqual(aufnahme.pruefe_ausgabe(aktiv, [("glide-1.4-tag-en",)]), aktiv)
                if os.name != "nt":
                    (aktiv / "seite.png").symlink_to(extern / "seite.png")
                    (Path(tmp) / "alias").symlink_to(marketing / "Archiv")
                    for ziel in (Path(tmp) / "alias", marketing / "1.4"):
                        with self.assertRaisesRegex(SystemExit, "D124"):
                            aufnahme.pruefe_ausgabe(ziel, [("seite",)])
                for ziel in ("Archiv/1.0", "../marketing/Archiv/1.0", "1.0", "1.4/alt", "unbekannt"):
                    with self.subTest(ziel=ziel), self.assertRaisesRegex(SystemExit, "D124"):
                        aufnahme.main(["--out", str(marketing / ziel)])
                for name in ("../alt", "C:\\alt", "/alt", "glide-1.0-alt"):
                    with self.subTest(name=name), self.assertRaisesRegex(SystemExit, "D124"):
                        aufnahme.main(["--out", str(marketing / "1.4"), name + "=light:home"])


if __name__ == "__main__":
    unittest.main()
