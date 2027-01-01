# Consumer-Übergabe Glide 1.4.6: Shell 0.27.1 / Bento 0.16.0 / System V1.141.50

Stand 01.01.2027 · Glide 1.4.6 · Glide-System V1.141.56 · Glide Shell 0.27.2 · Glide Bento 0.16.2 · Formate 27/2/2/2

> **Release-Freeze & Adoption-Gate:** Dieser konsolidierte Stand liegt auf dem isolierten Entwicklungsbranch `feat/d125-consumer-consolidation`. **Keine automatische Änderung produktiver Pins in STEPS oder Chess & Chains** vor vollständiger plattformübergreifender CI-Matrix (Windows, Linux, macOS), persönlicher Abnahme und ausdrücklicher Inhaberfreigabe.

## 1. Konsolidierter Umfang

- **Design Contract V2 (`D125`):** `glide_shell.design_contract` (`DESIGN_CONTRACT_VERSION = 2`, 55 semantische Layoutrollen inkl. `row.compact`, `row.navigation`, `row.standard`, `row.task`, `row.table`, `row.expanded`, `width.*`, `breakpoint.*`, `row_height()`).
- **Scrollbar-Fokus-Inset & `extra_inset` (`Shell 0.27.1`):** `widget_focus_inset(widget)`, `margin_scrollbar_geometry(..., right_inset=0)` und `ThemedAutoScrollbar.place_in_margin(..., inset=0, top_inset=None, bottom_inset=None, right_inset=None, min_width=8)`.
- **SettingsView-Härtung (`Bento 0.16.0`):** `G1` (`extra_inset` am `SettingsView`-Canvas), `G4` (`_clear_search_trace()` + `_untrace` am Menubutton), `G5` (`_RadioFlowFrame` für Radio-Gruppen bis 4 Optionen).
- **Gemeinsames portables QA-Orakel (`tools/glide_layout_qa.py`, `QA_CONTRACT_VERSION = "1.1.0"`):** 16 Fehlerklassen (10 Consumer-Layoutklassen + 6 D125-Dimensionsklassen), 19 exportierte Funktionen/Konstanten, frei von Glide-Fachlogik.
- **Revisionsgebundene Checkpoints (`framework_checkpoint.py`):** Historische Checkpoints (`93bd1124`, `e9508757`, `e0ab6d03`, `05af1e82`) bleiben ohne `glide_layout_qa.py` reproduzierbar (`qa_interface: null`); Stände ab Shell `0.27.1` erzwingen `tools/glide_layout_qa.py`.

## 2. Getrennte Übernahmeaufträge (§ 14)

### A. STEPS (`OA-STEPS-0270`)
- Quelle: Format-2-Checkpoint aus `feat/d125-consumer-consolidation` (`Shell 0.27.1`, `Bento 0.16.0`, `QA 1.1.0`).
- Schwerpunkte: Scrollbar-Fokus-Inset (`highlightthickness=2`) über `place_in_margin(..., inset=widget_focus_inset(canvas))`, `extra_inset`-Vertrag, Übernahme von `design_contract` V2 (55 Rollen) für produktive Listen-/Kartenabstände, Bindung an `tools/glide_layout_qa.py` (`assert_viewport_vertical_alignment`, `assert_outer_alignment`, `assert_row_geometry`), Abschluss von `OA-0043` (`R18`/`R19`).
- Produktiver Pin (`93c5cccf56c69cf0…`) bleibt bis zur Freigabe unverändert.

### B. Chess & Chains (`OA-CHESS-0270`)
- Quelle: Format-2-Checkpoint aus `feat/d125-consumer-consolidation` (`Shell 0.27.1`, `Bento 0.16.0`, `QA 1.1.0`).
- Schwerpunkte: Doppelte Karten-Innenabstände über `assert_outer_alignment(..., check_card_padding=True)` absichern, `SettingsView` G1/G4/G5-Übernahme inkl. Fokusstabilität (`test_settings_keeps_action_focus_across_rebuild`), Bindung an `design_contract` V2 und `tools/glide_layout_qa.py`.
- Produktiver Pin (`93c5cccf56c69cf0…`) bleibt bis zur Freigabe unverändert.
