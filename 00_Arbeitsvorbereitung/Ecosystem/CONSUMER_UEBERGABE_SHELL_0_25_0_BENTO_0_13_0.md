# Consumer-Übergabe Glide 1.4.5: Shell 0.25.0 / Bento 0.13.0 / System V1.141.47

Stand 31.12.2026 · Glide 1.4.5 · Glide-System V1.141.51 · Shell 0.27.1 · Bento 0.16.1 · Inhaltsstand damals (`d5694c40` / `4ca397f7`): Glide-System V1.141.47 · Glide Shell 0.25.0 · Glide Bento 0.13.0 · Aufgabenformat 27

> **Release-Freeze & Adoption-Gate:** Dieser Übergabestand liegt innerhalb des bestehenden Release-Freeze für Glide `1.4.5` auf PR #332 (`codex/freeze-145`). **Keine produktive Framework-Adoption in STEPS oder Chess & Chains** vor Abschluss der frischen plattformübergreifenden CI auf dem aktualisierten PR-#332-Kopf, erfolgreicher persönlicher Prüfung und ausdrücklicher Owner-Freigabe.

---

## 1. Qualifizierter Checkpoint & Revisionsbezug

| Merkmal | Wert | Status |
| --- | --- | --- |
| Glide-Repository / PR | `n05a-design/glide-to-do`, PR #332 (`codex/freeze-145` → `entwicklung`) | `OPEN` (nicht gemergt) |
| Ausgangsbasis `main` / `entwicklung` / PR #332 vorher | `ef49ed26164dc6041202848429cd7e66904a89e1` / `6c4b2c3acb9d7d1bcfa34633cbf176640c0e372b` / `debb56f25868173c8359b7e397e33d682c2a6256` | Verifiziert |
| Qualifizierter Code-Commit (`C1`) | `d5694c4088221363c9cce4797fe24eb50e9b84c9` (Tree `7cf8771535bfe04d8ba1d45aa8262356823344e2`) | Verifiziert |
| Checkpoint-Kennung (`snapshot_id`) | `64fd8fe2c2d73ee5230e69a4f2e9a1de76acdff4ff6a4b8aeff5b7a63ee41681` | Format 2 (`posix-path-codepoint`), **76 Dateien** |
| Byte-Vertrag | `source_byte_contract = "git-blobs"`, `source_has_local_changes = false` | Reproduzierbar |
| Versionen | App `1.4.5`, System `V1.141.47`, Shell `0.25.0` (`compat_since = 0.6.2`), Bento `0.13.0` (`shell_min = 0.25.0`), QA-Orakel `1.0.0` | Konsistent |
| Historischer produktiver Consumer-Pin (unverändert) | `93c5cccf56c69cf0a5bd62692c0d57c1dd23e16766f86de4f9da68c1bfa50503` (aus `e0ab6d03654093aa9934b214d33f8500b9125f95`) | Unverändert |
| Dauerhafter OneDrive-Übergabeort | `OneDrive-Persönlich/Dokumente/Glide-Pruefnachweise/2026-12-30-Consumer-Uebergabe-Shell-0.25.0-Bento-0.13.0/` | `LOCAL_VERIFIED` · `CLOUD_NOT_VERIFIED` |

Hinweis: Der nachfolgende reine Dokumentationscommit (`C2`) ändert **0 Byte** unter `01_Repository/Glide/src/glide/` und `01_Repository/Glide/scripts/`. Der Git-Blob-Checkpoint aus `C1` bleibt damit unverändert gültig.

---

## 2. Prüfsummen (SHA-256)

| Artefakt | SHA-256 |
| --- | --- |
| `checkpoint/CHECKPOINT.json` | `857fcbe267455c7f75085b298c6ba16da4b854d8e867db872ad644424c4f097f` |
| `checkpoint/src/glide_shell/SHELL_MANIFEST.json` | `991e46b22b13f0fb45856ac1ef9c98b74a398eb78fe067e411a4fa5685c9e9b7` |
| `checkpoint/src/glide_bento/BENTO_MANIFEST.json` | `83603946467a8565107feb7aab4329ccdb1e0d4ef512a5055809c46111e2362a` |
| `checkpoint/tools/glide_layout_qa.py` | `87bb318f1feed3af768696548f710ea72634d726c42c3193bace0215b17a3033` |
| `checkpoint/tools/shell_uebernehmen.py` | `e14fce259ce56cf5a0edbaeb5604c9e3af35aaa66356632eb654f082bc3b8e7d` |
| `checkpoint/tools/framework_checkpoint.py` | `3cfa3e8b28e59d2ebfc85e9ca03ebdd15628fb1a2bb5d9216e7b5ea1244c7e6d` |
| `.agents/skills/design-richtlinien/SKILL.md` (== `.claude/skills/...`) | `acc240bc840919bad025f7ec1c89f0ea4d1780fb8742fb13ce64899401df2f69` |
| `.agents/skills/glide-shell/SKILL.md` (== `.claude/skills/...`) | `7f698bd5760c4ebe6e78d93c7ac3d3700759021fb89d3e976680d5434f995061` |
| `.agents/skills/glide-bento/SKILL.md` (== `.claude/skills/...`) | `98234b7be16c6874055d1ff030702602adac32790e605a7a42adf3af179ca698` |
| `.agents/skills/glide-aufbau/SKILL.md` (== `.claude/skills/...`) | `84f8a943a812d75c82fbe14b195ecfd32d23a9022646a0b336be960038de4b5f` |

---

## 3. Öffentliche API-Änderungen (`0.24.1`/`0.12.0` → `0.25.0`/`0.13.0`)

`interface_changes` gegenüber Basis `0.6.2` (`7dcd8dc0`): **`removed = []`**, **`changed = []`** (100 % abwärtskompatibel).

| Modul / Klasse | Neue / erweiterte Schnittstelle | Verhalten |
| --- | --- | --- |
| `glide_shell.custom_controls` | `widget_focus_inset(widget) -> int` | Liest `highlightthickness` skalierungssicher über `winfo_pixels` in Pixeln (`>= 0`). |
| `glide_shell.custom_controls` | `margin_scrollbar_geometry(margin, *, preferred_width=14, min_width=8, min_clearance=1, right_inset=0)` | Berechnet `(bar_width, right_offset, extra_inset)`. Reserviert `right_inset` (z. B. Fokusrahmen) vor der Berechnung der verfügbaren Spur. Bei `margin - right_inset < min_width` gilt `extra_inset = (right_inset + min_width) - margin`. |
| `glide_shell.custom_controls` | `ThemedAutoScrollbar.place_in_margin(margin, *, visible=None, preferred_width=None, min_clearance=1, rely=0.0, relheight=1.0, inset=0, top_inset=None, bottom_inset=None, right_inset=None, min_width=8)` | Platziert die Scrollbar im rechten Rand unter Beachtung von Fokusrahmen-Insets (oben/unten per additivem `relheight + height=-v_inset`, rechts per `right_inset`), hebt sie per `tk.call("raise", ...)` an und gibt `(bar_width, right_offset, extra_inset)` zurück. |
| `glide_shell.custom_controls` | `ThemedAutoScrollbar._metrics()` (G3) | Für `quer < 12`: `track_pad_x = max(2, int(quer * 0.25))` → `4 px` sichtbarer Thumb bei `width=8` (vorher `2 px`); bei `width=12` weiterhin `6 px`. |
| `glide_shell.workspaces` | `WorkspaceHost._sync_actionbar()` | Blendet leere `actionbar`-Leisten via `pack_forget()` auf `0 px` aus. |
| `glide_bento.grid` | `BentoGrid._sync_header_frame()` (G2) | Mappt `_header_frame` nur bei vorhandenen Kindern (`not winfo_ismapped()` im Leerzustand; `0 px` Versatz). |
| `glide_bento.settings_view` | `SettingsView._sync_scrollbar()` (G1 + `extra_inset`) | Nutzt `place_in_margin(tokens.grid_margin, visible=..., inset=widget_focus_inset(self.canvas))` und wendet `extra_inset` nur im scrollbaren Zustand via `self.canvas.pack_configure(padx=(0, extra_inset))` an. Ergänzt `<Prior>`, `<Next>`, `<Home>`, `<End>` auf `self.canvas`. |
| `glide_bento.settings_view` | `SettingsView._clear_search_trace()` + Menubutton-`<Destroy>` (G4) | Idempotente Freigabe von `_search_trace` in `_rebuild()` und `_on_destroy()`. Menubutton-`var.trace_add` wird bei `<Destroy>` entfernt. |
| `glide_bento.settings_view` | `_RadioFlowFrame` (G5) | Bricht kompakte Radio-Gruppen (`<= 4` Optionen) zeilenweise linksbündig um und setzt `wraplength` bei Bedarf, ohne Abschneiden oder `<Configure>`-Schleifen. |
| `checkpoint/tools/glide_layout_qa.py` | `QA_CONTRACT_VERSION = "1.0.0"` | Offizielles, versioniertes, fachlogikfreies Consumer-Prüforakel für alle 10 Fehlerklassen (nicht im Runtime-Paket ausgeliefert). |

---

## 4. Kompatibilitätsanforderungen & `extra_inset`-Vertrag

- **Versionskopplung:** `SHELL_COMPAT_SINCE = "0.6.2"`; `glide_bento 0.13.0` erfordert `glide_shell >= 0.25.0`.
- **Plattformen / Python:** Python `3.11–3.14` (sowie `3.16.0a3` lokal geprüft), Tk `8.6`, `9.0`, `9.1`; keine externen Abhängigkeiten, Lizenz `MPL-2.0`.
- **Fokusrahmen in Consumer-Hosts (z. B. STEPS `highlightthickness=2`):** Bestehende Fokusrahmen müssen **nicht** entfernt werden. Stattdessen übergibt der Host `inset=widget_focus_inset(canvas)` an `place_in_margin(...)`.
- **Verbindliche Zuständigkeit für `extra_inset`:**

| Zustand | Verantwortung zentrale Komponente (`custom_controls`) | Verantwortung Consumer-Host / Viewport |
| --- | --- | --- |
| Regulärer Rand (`margin - right_inset >= min_width`, z. B. `16 px` / `right_inset=2`) | Liefert `bar_width=12, right_offset=3, extra_inset=0`; Scrollbar liegt frei zwischen Karte und Fokusrahmen. | `extra_inset == 0` → keine Änderung an `canvas`-Padding (`0 px` Layoutsprung). |
| Schmaler Rand (`0 < margin - right_inset < min_width`, z. B. `margin=6, right_inset=2`) | Garantiert `bar_width=min_width (8 px, Thumb >= 4 px)`, `right_offset=right_inset`, `extra_inset=4`. | Wendet `extra_inset` nur bei sichtbarer/scrollbarer Leiste als rechten Abstand an (`SettingsView._sync_scrollbar` setzt das bereits zentral um). |
| Fehlender Rand (`margin=0`) | Liefert `(8, right_inset, 8 + right_inset)`. | Schiebt Inhalt im scrollbaren Zustand um `extra_inset` nach innen (`0 px` Kartenüberlagerung). |
| Nicht scrollbarer Inhalt | Versteckt Scrollbar (`place_forget`/`pack_forget`/`grid_forget`), liefert `(0, 0, 0)`. | Setzt `extra_inset` auf `0` zurück; volle Inhaltsbreite. |
| Große Schrift / Skalierung | `widget_focus_inset` misst über `winfo_pixels`; Thumb nutzt `track_pad_x` proportional zur Breite. | Skaliert `grid_margin` / Schrift-Tokens genau einmal (D115). |

---

## 5. Offizielles Consumer-Prüfmodul (`tools/glide_layout_qa.py`, `1.0.0`)

STEPS und Chess & Chains importieren **niemals** `01_Repository/Glide/tests/integration/test_workspace_aussenfluchten.py` und pflegen keine abweichenden Orakelkopien. Stattdessen laden sie `tools/glide_layout_qa.py` aus dem Checkpoint (`CHECKPOINT.json["qa_interface"]`):

- **10 abgedeckte Fehlerklassen (`SUPPORTED_ERROR_CLASSES`):**
  1. `incomplete_content_width`
  2. `outer_horizontal_alignment`
  3. `double_inner_padding`
  4. `card_or_focus_overlap`
  5. `empty_actionbar_height`
  6. `empty_bento_header_height`
  7. `scrollability_layout_jump`
  8. `narrow_card_in_wide_container`
  9. `content_clipping`
  10. `vertical_shift_or_origin`
- **Exportierte Funktionen:** `pump_tk`, `widget_bounds`, `visible_surface_bounds` (Alias `_visible_surface_bounds`), `widget_focus_inset`, `assert_empty_rows`, `assert_outer_alignment`, `assert_no_layout_jump`, `assert_scrollability_stability`, `assert_no_content_clipping`, `assert_vertical_alignment`, `assert_viewport_vertical_alignment`, `assert_workspace_geometry`.
- **Adapter-Muster:**
  - **STEPS:** Lädt `tools/glide_layout_qa.py` in `tests/test_spacing_and_bento_compliance.py`; nutzt `assert_outer_alignment(..., viewport_canvas=vp.canvas)`, `assert_viewport_vertical_alignment(...)` (für die 2 STEPS-Vertikalproben) und `assert_empty_rows(bento_grid=grid_view)`. Behält alle produktspezifischen Prüfungen (`KeyboardDock`, `highlightthickness >= 2`, 1-/2-/3-Spalten-Startseite, Dialoge).
  - **Chess & Chains:** Lädt `tools/glide_layout_qa.py` in `tests/test_spacing_design_compliance.py`; nutzt `assert_outer_alignment(..., check_card_padding=True, viewport_canvas=...)`, `assert_empty_rows(...)` und `assert_no_content_clipping(...)`. Behält Brett-, D32-, Studio- und Stockfish-Prüfungen.

---

## 6. Befunde G1–G5 & Nachweisstand

| ID | Befund | Umsetzung in `C1` (`d5694c40`) | Lokaler Nachweis (Py 3.14.5/Tk 9.0.3 & Py 3.16.0a3/Tk 9.1.0) | Status |
| --- | --- | --- | --- | --- |
| **G1** | `SettingsView`-Scrollbar-Versatz (`14 px`) + `extra_inset` | `SettingsView._sync_scrollbar` nutzt `place_in_margin(..., inset=...)` und wendet `extra_inset` an | `test_workspace_aussenfluchten` (Matrix, Probe 1, Probe 10), `test_settings_view` (16/16) | Lokal qualifiziert; frische Cross-Platform-CI offen |
| **G2** | Leerer `BentoGrid._header_frame` (`1 px`) | `BentoGrid._sync_header_frame()` entmappt leeren Rahmen (`not winfo_ismapped()` prüfen, nicht `winfo_height() == 0`) | `test_workspace_aussenfluchten` (Probe 6), `test_bento_integration` | Lokal qualifiziert; frische Cross-Platform-CI offen |
| **G3** | `ThemedAutoScrollbar`-Thumb bei `width=8` (`2 px`) | `track_pad_x = max(2, int(quer * 0.25))` für `quer < 12` → `4 px` Thumb | `test_extra_inset_contract_narrow_missing_margins_and_negative_probe_10`, `test_bento_layout` | Lokal qualifiziert; frische Cross-Platform-CI offen |
| **G4** | `SettingsView.search_var`-Trace-Leak bei Zerstörung | Idempotentes `_clear_search_trace()` in `_rebuild()` und `_on_destroy()` + Menubutton-`<Destroy>` | `test_g4_repeated_settings_view_lifecycles_release_search_trace` (12 Zyklen, `trace_info() == []`, 0 Fehler) | Lokal qualifiziert; frische Cross-Platform-CI offen |
| **G5** | Abgeschnittene/unbedienbare Radio-Optionen | `_RadioFlowFrame` bricht `<= 4` Optionen zeilenweise um und setzt `wraplength` | `test_g5_radio_options_wrap_without_clipping_and_negative_probe_11` (640/480/1000/1280, DE/EN, Schrift 10/13, alle `invoke()`-Klicks OK) | Lokal qualifiziert; frische Cross-Platform-CI offen |

---

## 7. Upgrade- und Rollback-Anleitung (9 Schritte)

> **Wichtig für STEPS:** `scripts/rehearse_glide_adoption.py:103` prüft ausdrücklich auf die *erste* Bento-Übernahme (`not (source / "glide_bento").exists()`). Für das Upgrade `0.24.1`/`0.12.0` → `0.25.0`/`0.13.0` darf dieses Skript nicht unverändert verwendet werden.

1. Isolierten Arbeitsklon außerhalb OneDrive auf aktuellem Consumer-`main` anlegen; vollständiges Backup sichern.
2. Checkpoint-Commit (`d5694c4088221363c9cce4797fe24eb50e9b84c9`), `snapshot_id` (`64fd8fe2c2d73ee5…`) und SHA-256-Werte aus Abschnitt 2 pinnen.
3. Checkpoint prüfen: `python3 -B 01_Repository/Glide/scripts/pflege/framework_checkpoint.py --pruefen <ck>` (erwartet: Exit `0`, `unverändert`).
4. Vorabprüfung ohne Schreibzugriff: `python3 -B <ck>/tools/shell_uebernehmen.py --pruefen --mit-bento <stage_oder_src>`.
5. Übernahme mit externer Sicherung: `python3 -B <ck>/tools/shell_uebernehmen.py --mit-bento --sicherung <sicherung_aussen> <stage_oder_src>`.
6. Positive Prüfungen ausführen: `glide_shell.selftest` (16/16), `glide_bento.selftest` (16/16), `glide_shell.conformance`, Consumer-Compliance-Suite (über `tools/glide_layout_qa.py`), Produkt- und Datenregressionen.
7. Teilfehler-Simulation in isolierter Sandbox prüfen (bei Schreibfehler erfolgt automatischer atomarer Rollback).
8. Atomaren Rollback testen: `python3 -B <ck>/tools/shell_uebernehmen.py --zurueck <sicherung_ordner> <stage_oder_src>` und Byte-für-Byte-SHA-256-Vergleich gegen den Ausgangsstand (`0` Abweichungen).
9. Wiederholbare Neuübernahme in sauberem Zielordner ausführen.

*Lokaler Nachweis (30.12.2026):* Upgrade-Probe `0.24.2`/`0.12.1` (`6c4b2c3a`) → `0.25.0`/`0.13.0` (`64fd8fe2c2d73ee5`) → `--zurueck` (`73` Dateien bytegleich) → Neuübernahme erfolgreich abgeschlossen.

---

## 8. Plattformnachweise & aktualisierte Skills/Verträge

### Lokale native Nachweise (macOS arm64)
- **Python `3.14.5` / Tk `9.0.3` (offizielle macOS-CI-Version):**
  - `test_shell_importregel`, `test_shell_konformitaet`, `test_bento_layout`: PASS (2 py3.11 skips).
  - `test_design_vertrag_konsistenz`, `test_shell_uebernahme`, `test_versionspflege`: PASS (76 passed, 2 platform skips).
  - `test_standpruefung`: PASS (34/34); `standpruefung.py`: PASS (183 aktive Dokumente); `ablagegroesse.py`: PASS (2078 Dateien, 202 MB); `abgleich_07.py --pruefen`: PASS (`Abweichungen: keine`); `glide_shell.conformance`: PASS (`conform`).
  - `glide_shell.selftest`: PASS (16/16); `glide_bento.selftest`: PASS (16/16).
  - `test_workspace_aussenfluchten` (8 Alt-Negativregressionen + Probes 9–13 + G4/G5/`extra_inset`/`ListApp`/`SettingsView`-Matrix), `test_settings_view` (16/16), `test_settings_glide`, `test_bento_integration`, `test_shell_demohost`, `test_custom_controls`: PASS.
  - `test_framework_checkpoint.py` (gegen `C1`): PASS (`64fd8fe2c2d73ee5`, 76 Dateien, isolierter `-I`-Import von `tools/glide_layout_qa.py`).
- **Python `3.16.0a3` / Tk `9.1.0` (`tk scaling = 1.3346`):**
  - `test_workspace_aussenfluchten`, `test_settings_view`, `test_bento_integration`: PASS (`36/36`).
  - `test_framework_checkpoint.py`: PASS (`64fd8fe2c2d73ee5`, `76` Dateien, isolierter `-I`-Import von `tools/glide_layout_qa.py`; `native_evidence/py316_checkpoint_test.log`).

### Vorherige PR-#332-CI-Läufe (auf Altstand `debb56f2` — **nicht** gültig für `C1`/`C2`)
- `52673032079` (`Glide-Prüfung`): `Grundstufe`, `PowerShell-Bootstrap`, `Vollprüfung Windows x64`, `Vollprüfung Linux/Xvfb`, `Eigenständiges Paket Windows x64`, `Paket macOS arm64 (Versuch 3)` `success`; erste zwei macOS-Versuche `cancelled`.
- `52673033439`: `Grundstufe Linux` `success`.
- `52673036700` (`Glide-Paket macOS arm64`): `failure` (abgebrochen); `52682712093`: zum Prüfzeitpunkt `in_progress`.
- Für `C1`/`C2` ist ein **frischer** plattformübergreifender CI-Lauf auf dem neuen PR-#332-Kopf erforderlich.

### Aktualisierte Skills und Verträge
- `01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md` & `src/glide/glide_shell/DESIGN_RICHTLINIEN.md`
- `src/glide/glide_shell/{AKTUALISIERUNG.md,UPDATING.md,README.md,README.de.md}`
- `src/glide/glide_bento/{BENTO_DESIGN_CONTRACT.md,README.md,README.de.md}`
- `.agents/skills/{design-richtlinien,glide-shell,glide-bento}/SKILL.md` (bytegleich gespiegelt in `.claude/skills/`)
- `00_Arbeitsvorbereitung/Ecosystem/{E07A_STEPS_Integration.md,E07B_Chess_and_Chains_Integration.md}`

---

## 9. Fünfstufiger Qualifikationsstatus & offene Einschränkungen

| Stufe | Status | Nachweis / Begründung |
| --- | --- | --- |
| **1. Technisch implementiert** | **JA** | Commit `d5694c4088221363c9cce4797fe24eb50e9b84c9` (`C1`), `07_Python-Versionen` synchron, Format-2-Checkpoint `64fd8fe2c2d73ee5`. |
| **2. Lokal qualifiziert** | **JA (macOS arm64)** | Python `3.14.5`/Tk `9.0.3` + Python `3.16.0a3`/Tk `9.1.0`, Selftests, Konformität, G1–G5, Probes 1–13, Upgrade/Rollback-Probe. |
| **3. Plattformübergreifend qualifiziert** | **OFFEN** | Frischer CI-Lauf (Windows x64, Linux/Xvfb, macOS arm64) auf dem aktualisierten PR-#332-Kopf steht aus. |
| **4. Für Consumer freigegeben** | **NEIN (GESPERRT)** | Release-Freeze `1.4.5` und Adoption-Gate aktiv; keine Owner-Freigabe für Produktiv-Pin in STEPS oder Chess & Chains. |
| **5. Noch offen** | **JA** | Siehe offene Einschränkungen unten. |

**Bekannte verbleibende Einschränkungen:**
1. Windows-DPI-Abnahme (A10), Linux-X11-Nachprüfung für `C1`, Retina-/HiDPI-Sichtabnahme und Screenreader-Abnahme (VoiceOver/NVDA/Orca) sind für `C1` noch offen.
2. Die verbindliche M5-Leistungsreferenzmessung auf dem Ziel-Mac bleibt separat offen.
3. STEPS-spezifische `OA-0043`-Befunde (`R18`/`R19`, `F028`, `F029`, `A1`, `A2`, `B`, Pillow-Advisories) bleiben strikt von dieser öffentlichen Glide-Übergabe getrennt.
4. `labeled_choice` (> 4 Optionen), `_SettingsUnlistedRegistry` in STEPS sowie der `SettingsView`-`retheme`-Internzugriff in Chess & Chains bleiben Host-Adapter bis zur eigenen Etappe-B-Freigabe.
5. OneDrive-Cloud-Synchronisation ist lokal nicht maschinell bestätigt (`CLOUD_NOT_VERIFIED`).
