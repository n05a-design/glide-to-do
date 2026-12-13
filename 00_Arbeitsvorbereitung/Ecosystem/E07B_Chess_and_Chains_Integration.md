# E07-B – Chess & Chains: Shared Framework Integration (Arbeitsauftrag)

Stand 30.11.2026 (E07 freigegeben) · Glide 1.2.1 (Entwicklungs- und Abnahmestand) · Aufgabenformat 27 · Finaler Checkpoint **`75ec9e4f27811ea0`** (aus `main` @ `93bd1124a8d5e275edbe3d09365154b9ce327049`, GitHub-CI vollständig grün) · Shell 0.12.0 / Bento 0.5.0 · Softwarekatalog `2026.11.29` · Glide-System V1.103

Separat einsetzbarer Auftrag für den Entwicklungsagenten von Chess & Chains (https://github.com/n05a-design/chess-and-chains). Früher als E03 geführt (Zuordnung im [Entwicklungsplan §4.8.9](../Glide_Entwicklungsplan.md#489-fortschreibung-der-roadmap-d110-28112026)). Beide Folgeprojekte sollten denselben finalen `git-blobs`-Checkpoint **`75ec9e4f27811ea0`** nutzen; tatsächlich übernommen haben beide den Nachfolger `8a63d166…` (Bento 0.5.1, siehe Abschnitt 3). Dieser Glide-Auftrag hat Chess & Chains nicht verändert.

## 1. Ziel

Brett, Zugregeln, Engines, Partien, Rätsel, Varianten und Analyse bleiben in Chess & Chains; Shell und Bento übernehmen Fenster, Einstellungen, Übersichten, Statistiken, allgemeine Bedienung und die gemeinsame Ökosystem-Softwareübersicht. Das Projekt migriert **einmal** von Shell 0.6.2 auf den gemeinsamen Stand (**Shell 0.12.0**, kompatibel seit `0.6.2`, und erste Übernahme von **Bento 0.5.0**).

## 2. Bekannter Ausgangsstand (öffentlich gelesen, vom Agenten zu prüfen)

- Chess & Chains `main` @ `13b27f65` (gelesen 28.11.2026), `__version__` 0.3.0, keine Veröffentlichung, Python ≥ 3.11; `src/glide_shell` 0.6.2 aus Glide `7dcd8dc0`, kein Bento.
- Funktionsbestand und Tests prüft der Agent vor jeder Änderung; Arbeitsstand sichern.

## 3. Verbindlicher Framework-Checkpoint (E06 Final / E07)

**Freigegeben und vollständig verifiziert.** Verbindlicher gemeinsamer Checkpoint für STEPS und Chess & Chains:

- **Snapshot-Kennung:** `75ec9e4f27811ea072702c1a6ab42e32e9a7034efb8abd27092593723a1f4c27` (Kurzform `75ec9e4f27811ea0`)
- **Quellcommit (`main`):** `93bd1124a8d5e275edbe3d09365154b9ce327049` (PR #202 gemergt; GitHub-CI `Glide-Dokumentation` `46323091770`, `CodeQL` `46323091481`, `Glide-Paket macOS arm64` `46323091732`, `Glide-Prüfung` `46323091768` inkl. Linux/Windows Tk 9.1 Vollprüfung und Windows PyInstaller vollständig `success`)
- **Vertrag:** `source_byte_contract: git-blobs`, `source_has_local_changes: false`, 69 Dateien (Shell `0.12.0`, Bento `0.5.0`, `ECOSYSTEM_CATALOG.json` `2026.11.29`, 6 `brand_assets/*.{svg,png}`, Werkzeuge und portabler 22-Punkte-Standard)
- **Provenienzabgleich 05.12.2026 (dokumentiert, nicht neu freigegeben):** Historischer E07-Ausgangspunkt bleibt `75ec9e4f27811ea0` (oben). Tatsächlich übernommen haben beide Folgeprojekte am 01.12.2026 den Snapshot `8a63d166a5f9ce85b0a3394bc3e3d6f26955fbfc8926abd47070bb8849c86895` aus Quellcommit `e950875776234c7409f163f8f2fc3cb3c16b4d8c` (`git-blobs`, ohne lokale Abweichungen, 69 Dateien; Shell `0.12.0`, Bento `0.5.1`, Glide-System 1.105, App 1.2.1, Katalog `2026.11.29`).
  - Manifeste: [STEPS `manifests/glide/CHECKPOINT.json` @ `04d0f17`](https://github.com/n05a-design/steps/blob/04d0f17fede6442e83843e727954002f988ea277/manifests/glide/CHECKPOINT.json), [STEPS `GLIDE_INTEGRATION_MANIFEST.json`](https://github.com/n05a-design/steps/blob/04d0f17fede6442e83843e727954002f988ea277/GLIDE_INTEGRATION_MANIFEST.json), [Chess & Chains `GLIDE_INTEGRATION_MANIFEST.json` @ `e1b5140`](https://github.com/n05a-design/chess-and-chains/blob/e1b5140bb7d1dd14fec2e2c821f576db027ded4f/GLIDE_INTEGRATION_MANIFEST.json).
  - Byteprüfung: `framework_checkpoint.py --commit` erzeugt beide Snapshots aus Git-Blobs mit identischen Pfaden, Größen und SHA-256; `--pruefen` meldet „unverändert“. Die dokumentierten Kennungen entstehen bei Windows-Pfadsortierung, unter Linux liefert das Werkzeug wegen der Sortierung eine andere Kennung (Werkzeugbefund). Die Folgeprojekte vendoren 65 der 69 Dateien bytegleich; die beiden Manifeste sind die übernommenen Fassungen, die zwei Werkzeuge liegen nicht im Projekt.
  - Unterschied zu `75ec9e4f`: 20 Dateien, darunter Bento-Code (`__init__.py`, `card.py`, `layout.py`, `selftest.py`, Python-3.11-Importfix), Bento- und Shell-Dokumente, beide Manifeste und `tools/shell_uebernehmen.py`; Shell-Python-Code unverändert.
  - Belege: [QA-Nachlauf](../../01_Repository/Glide/docs/07_QA_BERICHT.md#d112-prüfnachlauf-und-e07-provenienz-05122026). Ein neuer kanonischer Checkpoint braucht eine Inhaberentscheidung; Änderungen an Chess & Chains gehören in einen eigenen Auftrag dort.
- **Historische Nachweise (unverändert erhalten):** `0c7c725f04cc9a9a` (E06-V lokal), `a75783840fa855fe` (`a5662506`), `4e8758439cf3ffe7`, `11188a482886d777cf70ce597a79d6ebb854cb53` (E06-Korrektur). Benötigt werden `CHECKPOINT.json`, beide Framework-Pakete samt `brand_assets/` und die Werkzeuge.

1. Checkpoint prüfen: `python3 -B <checkpoint>/tools/framework_checkpoint.py --pruefen <checkpoint>` → „unverändert“.
2. Aktuellen Ausgangsstand im Folgeprojekt belegen. Commit, Shell-/Bento-Manifeste und Host-Version gegen den historischen Hinweis in Abschnitt 2 prüfen. Abweichungen vor der Übernahme klären und vorhandene Änderungen sichern.
3. Vorab prüfen: `python3 -B <checkpoint>/tools/shell_uebernehmen.py --pruefen --mit-bento <quellordner>`; jeder Befund unter „Host-Vertrag“ wird zuerst im Projekt gelöst.
4. Übernehmen mit Sicherung außerhalb des Projekts: `python3 -B <checkpoint>/tools/shell_uebernehmen.py --mit-bento --sicherung <ordner> <quellordner>` (der Checkpoint vermerkt `framework_snapshot` im Manifest der Kopie und übernimmt `ECOSYSTEM_CATALOG.json` sowie `brand_assets/{glide,steps,chess-and-chains}.{svg,png}`). Für dieses Projekt ist es die erste Bento-Übernahme.
5. Rückkehr: `--zurueck <sicherung>` verwendet den ausgegebenen Sicherungsordner und stellt den gesicherten 0.6.2-Zustand bytegenau wieder her (entfernt unverändertes Bento und `brand_assets/`). Abweichungen und fremde Dateien zuerst klären.
6. Vertrag und Grenzen: `src/glide_shell/AKTUALISIERUNG.md` im Checkpoint.

Nie aus einem Glide-Arbeitsbaum übernehmen; verwaltete Framework-Kopien bleiben unverändert.

## 4. Pflicht: produktive Integration (nicht nur Dateien kopieren)

| System | Verpflichtend | Erwartung |
|---|---|---|
| Shell-Fundament | ja | `AppHost` mit `add_shutdown`/`shutdown`, `workspaces` für die Fachbereiche, `modal_session`, `window_lifetime`, `desktop_adapter`, `runtime_paths` |
| Designsystem | ja | `color_roles.ThemeProvider` mit eigener Chess-&-Chains-Markenfarbe (`#2447D8`); eigene allgemeine Farb-/Knopf-/Suchfeldlösungen kontrolliert ablösen (`controls`) |
| Einstellungen | ja | `settings_registry` neben dem eigenen Speicherformat; kein Formatwechsel ohne Sicherung |
| Gemeinsamer Softwarekatalog & Marketing (E06-M) | ja | „Über“ mit `software_catalog.system_info`; vollständige Softwareübersicht produktiv über `glide_bento.marketing.PortfolioView(..., current_id="chess-and-chains", include_current=True)` direkt aus `ECOSYSTEM_CATALOG.json` und `glide_shell/brand_assets/` (siehe Abschnitt 4.1) |
| Symbole | ja | `symbols`/`symbol_picker`; fachliche Sammlungen als Anbieter des Projekts mit Lizenzangabe |
| Bento | ja, wo Kennzahlen/Übersichten bestehen | `charts`/`data` mit Daten des Projekts; Fachberechnung bleibt im Projekt |
| Caches/Hintergrund | wo Ressourcen oder lange Arbeit anfallen | `resources.BoundedCache`, `background.TaskQueue`; keine unbegrenzten Caches |
| Konformität | ja | `python -m glide_shell.conformance <quellordner>` → conform; Selbsttests Shell 16/16, Bento 16/16 |
| Entwicklungsstandards | ja | Portable **22-Punkte-Abschlussregel** aus `glide_shell/KI_ANLEITUNG_NEUE_PROJEKTE.md` (§10) / `AI_GUIDE_NEW_PROJECTS.md` im Projekt verankern (ohne Glide-spezifische Versionsnummern) |

### 4.1 Verbindliche Abnahmekriterien für das gemeinsame Ökosystem-Marketing (E06-M)

- **Gemeinsamen Softwarekatalog produktiv übernehmen:** `software_catalog.load_ecosystem()` und `glide_bento.marketing.PortfolioView` ohne eigene parallele Marketing- oder Katalogkopie einbinden.
- **Alle drei Projekte anzeigen:** **Glide**, **STEPS** und **Chess & Chains** erscheinen gemeinsam in fester Reihenfolge (`include_current=True`).
- **Alle drei Original-Produktlogos anzeigen:** Die freigegebenen Markenressourcen aus `glide_shell/brand_assets/` werden über `CatalogLogoProvider` (mit `BoundedCache` und strenger SVG-/PNG-Prüfung) unverzerrt und in ihren Originalfarben dargestellt – keine Buchstabenkacheln als reguläre Darstellung.
- **Alle drei offiziellen GitHub-Beschreibungen vollständig anzeigen:** Vollständige Beschreibungen direkt in den Karten (nicht nur im Tooltip oder extern), getrennt von Kurzbeschreibung und Funktionsliste.
- **Eigene Anwendung korrekt kennzeichnen:** `current_id="chess-and-chains"` markiert ausschließlich die Chess-&-Chains-Karte als **„Diese Anwendung“** (DE) bzw. **„This app“** (EN) im eigenen Host-Akzent; Markenfarben anderer Produkte verändern das Chess-&-Chains-Theme nicht.
- **DE/EN konsistent unterstützen:** Produktbeschreibungen, Status-, Lizenz- und Link-Beschriftungen in Deutsch und Englisch umschaltbar.
- **Offline-Fähigkeit und Datenschutz bewahren:** Keine Netzabfragen, keine Telemetrie, kein automatisches Öffnen von Links (nur per explizitem Klick über den Host-Öffner).
- **Gemeinsame Ressourcen verwenden:** Ausschließlich die über den Checkpoint mitgelieferten Katalog- und Logo-Dateien nutzen; keine getrennten lokalen Marketing-Kopien oder doppelten Logos pflegen.
- **Produktive Sicht- und Bediennachweise erstellen:** Aufnahmen in Hell/Dunkel, DE/EN, schmaler und breiter Fenstergröße sowie Nachweis für Fokus, Schließen (Escape), Wiederöffnen und Link-Klick-Callback.

## 5. Rückmeldevertrag

Fehlende allgemeine Funktionen nicht lokal bauen, sondern melden: anforderndes Projekt, Anwendungsfall, Checkpoint, genutzte Komponenten, fehlende Funktion, Datenvertrag, Interaktion, Wiederverwendbarkeit, Plattformen, Designanforderungen, Abnahmekriterien, Risiken ([Entwicklungsplan §4.8.2](../Glide_Entwicklungsplan.md#482-governance-und-rückmeldevertrag)).

## 6. Abnahme

Start und Bedienung (Windows; macOS/Linux soweit verfügbar), Konformität und Selbsttests aus der Kopie grün, alle Kriterien aus Abschnitt 4.1 inkl. Sicht- und Bediennachweisen erfüllt, Fachregressionen vor und nach der Integration grün, Datensicherung vor Formatänderungen, Leistungsmessung vorher/nachher mit eigenen Werkzeugen (keine Übernahme der Glide-Zahlen), Liste gemeldeter Framework-Anforderungen, Kompatibilitätszeile für die Matrix in Glide. Alle Prüfläufe unbeaufsichtigt (kein Dialog wartet auf den Inhaber).

## Folgeauftrag Unified Foundation M1/M2 (13.12.2026)

Startbasis für diesen Nachlauf ist der geprüfte Main `daaf84d643e94dea79342dc80ae549d019713cfc` (historischer Vergleich `c78c57c625e0b9a85037e05ec75de8c9eb1b3ceb`). Die produktive `SettingsView` ist vorhanden. Der eingebundene Pin `240d2b605216bc2d` bleibt bis zur gesondert freigegebenen Übernahme gültig. Der am 13.12.2026 vom Inhaber freigegebene M2-Übernahmepin ist `d10a92005e2e2c50c76d5cadb2049a1c9973d601b14d2b36a80fc12e75ccc6ae` aus Glide-Main `448515ff31ece5361c863aa0130e9a8097bdf7b1` mit Shell 0.18.0, Bento 0.9.0 und System V1.133.1. Shell-Manifest SHA-256: `5b90a5219d3329019ae1bd3891083b86fcdf7aecc58c041df8e8bae602555b6d`. Bento-Manifest SHA-256: `1c04e263c35faddca59436187334e2f510f274b1f3b5ed2516fd8b839af76bac`. Vor Start Pin, Quellcommit und beide Manifest-Prüfsummen mit dem [QA-Nachweis](../../01_Repository/Glide/docs/07_QA_BERICHT.md#m2-checkpoint-nach-auftrag-02) abgleichen. Nur auf isoliertem Produktbranch und nach eigenem Host-Auftrag beginnen.

1. Mit künstlichen Daten die bestehenden Einstellungen aus src/chess_and_chains/storage/settings.py und src/chess_and_chains/ui/settings_window.py gegen das vorhandene Inventar abgleichen. Typ, Standard, DE/EN-Label, Bereich, Zeitpunkt, Zurücksetzen, Altbestand und Kategorie A–E aus dem Masterplan belegen.
2. Aus der Checkpoint-Ablage ausführen: `python -B <Checkpoint>/tools/shell_uebernehmen.py --mit-bento --sicherung <Sicherung-außerhalb-Repo> src`. Danach denselben Werkzeugpfad mit `--pruefen --mit-bento src` ausführen. Update- und Rückkehrprobe aus einer getrennten synthetischen Kopie mit `--zurueck <Sicherung> --mit-bento src`.
3. Produktspezifische Adapter prüfen. Temporäre Scroll- oder Header-Anpassungen erst entfernen, wenn die neue gemeinsame Oberfläche denselben Tastatur-, Fremdbindungs- und Geometrievertrag nachweist. Produktspeicherung, Systemsprachmarke und Fachzustand im Host belassen.
4. Abnahme in Chess & Chains: scripts/verify_glide_integration.py, tests/test_settings_window.py, ADR-010, Vorschau/Verwerfen/Speichern/Escape, PQ04.5 mit stabiler Studio- und Puzzle-Identität, vollständiges Checks-Gate. Format- und Produktdaten unverändert verifizieren. Plattform, Revision, Logs, Paketstatus und verbleibende Owner-Gates in dessen kanonischer Übergabe nachführen. Ergebnis und Checkpoint-ID an Glide M2 zurückmelden.
