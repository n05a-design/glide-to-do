# Branch-Konsolidierung auf main (10./11.12.2026)

Stand 11.12.2026 · Glide 1.3.1 · Aufgabenformat 27 · Ausgangs-main `e6516f9d`, danach PR #238 (`40529200`), #242, #239 bis #241 (main `3c43321b`).

Dieses Protokoll belegt, was aus den Entwicklungsbranches in main übernommen wurde und warum der Rest nicht übernommen wird. Wiederherstellung aller Stände: OneDrive-Archiv `glide-archiv-2026-12-11` (Git-Bundle mit 126 Refs, Patches je Branch, SHA-256-Manifest, Anleitung; Wiederherstellungsprobe 126/126 SHAs identisch). Verfahren: Merge-Base, `git cherry` (Patch-IDs), Datei- und Zeilenabgleich gegen main, bei Code zusätzlich Lauf der Branch-Prüfung gegen main. Klassen: 1 identisch, 2 äquivalent, 3 durch neuere Implementierung ersetzt, 4 historisch, 5 noch zu übernehmen.

| Branch (Head) | Befund | Klasse | Ergebnis |
|---|---|---|---|
| `claude/project-thread-8yt71s` (`6f828d9e`) | D113, Shell 0.15.0 | 1 | Über PR #238 in main |
| `claude/project-thread-5k0tpy` (`82ddc163`) | WA-62 | 5 | PR #237, mit lokalem Stand `d8d85f71` und Main `3c43321b` zusammengeführt |
| `backup/glide-qa-fortsetzung-2026-12-01` (`cac9a5ab`) | Checkpoint-Blobprovenienz, Bento-Rückkehrschutz, Symbolknopfbreite, Mindestgrößenprüfungen | 2 | in main vorhanden (`framework_checkpoint.py` `git-blobs`, `_bento_fuer_rueckkehr_pruefen`, Tests T330 ff.) |
| `codex/pruefrest-2026-12-01` / `-12-02` (`3158592b`, `4398529c`) | T331-Prüfung `test_shell_uebernahme`, T150-Startseitenprüfung, Doku-Stände | 5 / 3 | Umbenennung statt `rmtree` und T150-Eingabe-/Wiedereinblendprüfung übernommen; die Erwartung ohne „start“ in `home_tiles_hidden` widerspricht der neueren Migration in main und wird bewusst nicht übernommen; Doku-Stände überholt |
| `backup/onedrive-lokal-2026-12-01` (`e35c7aef`) | Master-Prompt-Paket 27.11.2026 mit 13 Prompts und acht Referenzaufnahmen | 5 | unverändert nach `Archiv_Owner_Referenzmaterial/` |
| Lokaler Arbeitsstand `4398529c` (untracked) | Gemeinsamer Entwicklungsvertrag, Pakete A bis F, Integrationsregister | 5 | nach `Archiv_Owner_Referenzmaterial/`; Fensterbilder `tests/qa-1.3.0` (rund 700 MB) nur im OneDrive-Archiv |
| `docs/phase3-owner-2026-12-03` (`884cfd44`) | Owner-Rückmeldung 03.12.2026: Produktinfo, Startseite, Erfassung, Seitenleiste, Listen (D108) | 5 | in [Arbeitsrichtung](../01_Repository/Glide/docs/ARBEITSRICHTUNG.md), [Entwicklungsplan](Glide_Entwicklungsplan.md), [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und manuelle Prüfliste ergänzt; veraltete Statuszeilen (PR #211 „DO NOT MERGE“) nicht übernommen |
| `design-shaye-v1-0-0-documentation-analysis` (`16b7bd8f`) | DE/EN-Lokalisierung Ansichten, GitHub-Governance, Übergabestände | 3 | i18n-Patch bereits in main; Issue-Formulare und Governance in main vorhanden; Übergabestände historisch |
| `feat/glide-ecosystem-marketing-parity` (`5dc293d8`) | Bento 0.5.5 `EcosystemAboutView` | 3 | main führt Bento 0.5.7 |
| `feat/glide-phase-iii-post221-prep` (`57bd6ff3`) | sechs von acht Patches in main, Rest Merge- und Lieferstandsdateien | 3 | ersetzt |
| `ishayei-glide-phase-iii-ai-workspace` (`80712cda`) | KI-Arbeitsbereich P08, Integritätshärtung | 3 | ersetzt durch PR #216 (gemergt 06.12.2026) mit weiterreichender `ai_workspace.py`; **P08 bleibt BLOCKIERT**, PDF-Fail-close aktiv, M15 deaktiviert |
| `claude/etappe4-release-v1` (`f62e7bd8`), `glide_ci_recovery` (`8fba89a0`) | Release-Stand 1.0.0 und CI-Wiederherstellung (Versionsstand 3.70.0 auf 1.0.0) | 4 | historisch, nur im Archiv |

Die Kette PR #239 bis #241 (G1 bis G3, D114) ist inzwischen in main gemergt (`3c43321b`). Die Integrationsprobe #244 (Branch `claude/project-thread-demgma`, Head `d2615baa`, kombinierte #242 und G1 bis G3) wurde geschlossen und nicht gemergt; Baumabgleich gegen main `3c43321b`: sechs Dateien weichen ab, ausnahmslos als ältere Fassung (Shell 0.15.1 ohne die Härtung von `set_sidebar_state` und Fokusrückfall in `workspaces.py`, ohne den zugehörigen Test, ohne den DESIGN_RICHTLINIEN-Absatz, Registerzeile und CHANGELOG-Formatierung). Es gibt keinen fehlenden und weiterhin gültigen Inhalt, nichts wird übernommen. Der Remote-Branch wird nach Owner-Freigabe gelöscht; der Stand ist im OneDrive-Archiv (`glide-ergaenzung-2026-12-11.bundle`, `refs/remotes/origin/claude/project-thread-demgma`) wiederherstellbar.
