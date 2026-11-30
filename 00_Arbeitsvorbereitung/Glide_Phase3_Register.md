# Glide – Phase-III-Entwicklungsregister (persistent)

Stand 30.11.2026 · Branch `feat/glide-next-product-development` · Worktree `%USERPROFILE%\dev\glide-next` · Ziel: Glide 1.3.0 als Entwicklungskandidat (Version erst bei tatsächlichem Umfang, D104) · Format 27 · Shell 0.12.0 · Bento 0.5.0 · Systemregister V1.103 (Fortschreibung bei Abschluss prüfen).

**Fortsetzungsbefehl:** „Setze das persistente Glide-Phase-III-Entwicklungsprogramm im bestehenden Worktree fort. Lies zuerst die aktuelle Übergabe und das Entwicklungsregister. Beginne unmittelbar mit der nächsten offenen konkreten Implementierungsaufgabe. Führe die 24 Entwicklungspakete nach ihren tatsächlichen Anforderungen und Abnahmekriterien weiter. Sichere und dokumentiere den Fortschritt vor Erreichen der Kontextgrenze.“

**Status:** OFFEN · IN BEARBEITUNG · TEILWEISE UMGESETZT · IMPLEMENTIERT · GEPRÜFT · ABGESCHLOSSEN · BLOCKIERT · ZURÜCKGESTELLT. IMPLEMENTIERT ≠ ABGESCHLOSSEN (Abschluss erst mit Abnahme, Tests, Doku, Versionspflege).
**Prioritäten:** P0 Datenintegrität/Sicherheit/Abstürze/Framework · P1 Projektübersicht, Inline-Erfassung, Editor, Tagesplanung, Suche, Performance, Rendering, Accessibility, Dokumente · P2 KI, Konkurrenzanalyse, Code, Marketing, GitHub, Paketierung, Signierung · P3 große neue Bereiche.
**Grenzen (gelten immer):** kein Push/Merge/Tag/Release, keine echten Nutzerdaten (`GLIDE_DATA_DIR` temporär), keine Formatänderung ohne Auftrag, Checkpoint `75ec9e4f27811ea0` unverändert, STEPS/Chess & Chains unberührt, kein Data Agent Kit/GCP, keine neuen Abhängigkeiten ohne Freigabe. Die Master-Aufträge (III, III-B, III-C) liegen nur im Chatverlauf; ihr Inhalt ist je Paket unten verdichtet. `app.pyw` nie ganz lesen – per `Select-String`/Zeilenbereich.

## Pakete

| # | Paket | Prio | Status | Umsetzung / Commits | Offen · nächste Aktion |
|---|---|---|---|---|---|
| 01 | Projektübersicht, Bento (`project_dashboard.py`, `app.pyw` `refresh_project_dashboard`, `open_project_from_dashboard`, `de/en.json`) | P1 | TEILWEISE UMGESETZT | Quote-/Wissenskarte, Tabellenspalten, Gesamtquote, Navigation Zeile→Projektordner; `67204889`, Navigation+Tests siehe `git log` | Sichtnachweise (Skript `scripts/sichtnachweis_projektuebersicht.py` braucht interaktiven Desktop – in Agentensitzung `screen grab failed`), Undo/Redo-Prüfung, Doku DE/EN, Systemregister/D104, Lieferabgleich 07 |
| 02 | Aufgaben/Inline-Erfassung | P1 | OFFEN | – | Einsatzorte inventarisieren (`Select-String` „quick_add“, `capture`), Szenarien Enter/Esc/Entwurf/Doppelanlage prüfen |
| 03 | Tageskapazität, Puffer, Wochenplanung (`planning.py`, `day_proposal.py`, `week_planning.py`, `day_relief.py`) | P1 | OFFEN | – | WA-Anforderungen lesen, Randfälle prüfen, abgeleitete Anzeige bevorzugen |
| 04 | Editor/Blöcke/Kapitel (`page_markdown.py`, `chapters.py`) | P1 | OFFEN | – | Zwischenablage- und Blockgriff-Defekte reproduzieren |
| 05 | Rechtschreibung M15 (`glide_shell/spellcheck.py`) | P1 | OFFEN | – | Entscheidungsmatrix, Backend-Erkennung |
| 06 | Suche (`content_search.py`) | P1 | TEILWEISE UMGESETZT | `d59df406` Mehrwort-Ausschnitt | Phrasen, Umlaute, Invalidierung, Navigation |
| 07 | Dokumentenbibliothek/PDF | P1 | OFFEN | – | Ist-Analyse, PDF-Parser-Vergleich |
| 08 | KI-Arbeitsbereich (`ai_workspace*.py`) | P2 | OFFEN | – | Workflow-Prüfung, Übergabepakete |
| 09 | Designsystem/GUI-Prüfung | P1 | OFFEN | – | braucht Desktop-Aufnahme (siehe 01) |
| 10 | Accessibility/Tastatur | P1 | OFFEN | – | Bedienwege ohne Maus |
| 11 | Performance | P1 | OFFEN | – | Baseline mit vorhandenen Skripten |
| 12 | Rendering/Caching | P1 | OFFEN | – | Wiederholungsläufe auf Ressourcenwachstum |
| 13 | Architektur | P2 | OFFEN | – | Hotspots aus 11/12 ableiten |
| 14 | Datensicherheit | P0 | OFFEN | – | Fehlerinjektion, Profil-Wiederherstellung |
| 15 | Framework-Härtung | P0 | TEILWEISE UMGESETZT | `94f2baa2` | Gegenproben Prozessabbruch/Fehler im Rollback; „atomar“ nur bei Nachweis |
| 16 | Wettbewerbsanalyse | P2 | OFFEN | – | Websuche, Matrix mit Quellen/Abrufdatum |
| 17 | Kanban/Pinnwand/Mindmap/Vorlagen | P3 | OFFEN | – | Bestandsaufnahme |
| 18 | Marketing | P2 | OFFEN | – | nach 16 |
| 19 | GitHub-Qualität | P2 | OFFEN | – | lokale Dateien prüfen, keine Remote-Änderung |
| 20 | Signierungsstrategie | P2 | OFFEN | – | Preisrecherche offizielle Quellen |
| 21 | Paketierung/Distribution | P2 | TEILWEISE UMGESETZT | `ba629675` | Linux-PoC, Bauwerkzeuge |
| 22 | Release/Lieferkette | P2 | OFFEN | – | Workflows: Pinning, Rechte, SBOM |
| 23 | Testqualität | P1 | OFFEN | – | laufend mit jedem Paket |
| 24 | Doku/Version/Ablage | P1 | TEILWEISE UMGESETZT | `16d02b39` | laufend; Systemregister V1.103 vs. Änderungen klären |

## Prüfstand (30.11.2026)
Bestanden: `tests.unit.test_project_dashboard` (7), `tests/integration/test_ecosystem_glide.py` (Tk, inkl. Quote, Wissensdokumente, Änderung bei offener Übersicht, Navigation), `tests/unit/test_i18n.py` (24). Nicht ausgeführt: Vollprüfung D51, Undo/Redo-Dashboard, Sichtnachweise.
