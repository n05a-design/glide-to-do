# Consumer-Übergabe Glide 1.4.5: Shell 0.27.1 / Bento 0.16.0 / System V1.141.50 (Interner Kandidat)

Stand 01.01.2027 · Glide 1.4.5 · Glide-System V1.141.55 · Glide Shell 0.27.2 · Glide Bento 0.16.2 · Formate 27/2/2/2

> **INTERNER KANDIDAT / ADOPTION GESPERRT (§ 15):** Dieser Stand ist ein interner Konsolidierungskandidat auf `feat/d125-consumer-consolidation`. Der direkte Abgleich mit der Windows-Konsolidierung (`592fec3e` / `8586af4d` / `edef040a` / `AB145`) ist auf diesem Mac als **`BLOCKED`** ausgewiesen, da das Windows-Übergabepaket dort noch nicht synchronisiert vorliegt. **Keine automatische Änderung produktiver Pins in STEPS (`OA-STEPS-0270`) oder Chess & Chains (`OA-CHESS-0270`)** vor Windows-Multi-Source-Abgleich, vollständiger plattformübergreifender CI-Matrix, persönlicher Abnahme und Inhaberfreigabe.

## 1. Änderungen gegenüber 0.27.0 / 0.15.0

- **P1 Gemalte Kartenkonturen & `RoundedContainer`:** `scripts/qa/glide_layout_qa.py` (`QA_CONTRACT_VERSION = "1.2.0"`, 18 Fehlerklassen, 21 Exporte) ergänzt `measure_surface` und `assert_surface_matches_widget` (getrennte Widget-/Polygonmessung, Canvas-Ursprung, Konturbreite/2, `tk_scaling`, Erkennung verborgener/schmalerer Flächen); `RoundedContainer._draw`/`_draw_gradient` schließt den `1 px`-Konturversatz (`w - 1 - pad`).
- **P2 & CC48b in `Bento 0.16.0`:** `BentoGridSpec.max_columns` (`layout.py`) begrenzt Settings-Kategorien auf `max_columns=max(1, min(3, len(cards)))` ohne Änderung des Dashboard-Standards (`max_columns=None`, `span="auto"`); `SettingsView._trailing_margin()` wendet symmetrische rechte Ränder konsistent mit `widget_focus_inset` an.
- **G4 Produktiver `SettingsDialog`-Lifecycle:** 4 fehlende `Variable.trace_remove`-Bindungen in `settings_dialog.py` (`picker`, `number`, `profile_logo`, `weekday_capacity`) geschlossen (`0/60` gehaltene Views/Dialogs/Traces über 60 Öffnungs-/Schließzyklen).
- **Aqua Quit Cleanup (`Shell 0.27.1`):** `app_host.install_close` bereinigt `::tk::mac::Quit` und Delete-Trace idempotent bei `<Destroy>` ohne Überschreibung späterer Consumer-Handler (geprüft unter Aqua Tk 9.1.0 und Tk 9.0.3).
