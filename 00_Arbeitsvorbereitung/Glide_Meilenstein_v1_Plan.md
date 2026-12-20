# Meilenstein- und Fahrplan zu Glide

Stand 20.12.2026 (Meilenstein v1.0 abgeschlossen; aktive Nachfolgeentwicklung siehe [Entwicklungsplan](Glide_Entwicklungsplan.md) & [Übergabe](Glide_Uebergabe.md)) · Glide 1.4.0 (Komponentenstände dieser Angabe sind historisch dokumentiert und nicht fortgeschrieben; aktuell siehe Übergabe, Abschnitt Status 1.4.0) · Aufgabenformat 27 · Glide-System V1.102 · Glide Bento 0.5.0 · Glide Shell 0.12.0 · Lokalisierung DE/EN vollständig (V1.70–V1.81) · Showcase „Stadtlicht“ zweisprachig mit eigenen Fotos (MPL-2.0) · Erster öffentlicher Prerelease **v1.0.2** am 23.11.2026 veröffentlicht; Homebrew/winget-Einreichung bleibt nach Tor I3 dem Inhaber vorbehalten.

> [!NOTE]
> **Abgeschlossener Meilensteinplan (historischer v1.0-Schnitt):** Dieses Dokument beschreibt den Release-1.0-Meilenstein (D93) bis zum Prerelease `v1.0.2` (23.11.2026). Die aktive Weiterentwicklung (Master-Serie Teile 01–13, Ecosystem E01–E08, Shell 0.12.0, Bento 0.5.0, Aufgabenformat 27) steuert ausschließlich der [Entwicklungsplan](Glide_Entwicklungsplan.md).

Dieser Plan dokumentiert den strategischen Schnittpunkt (Feature Freeze / D93) sowie die erfolgreiche Umsetzung und Veröffentlichung des ersten öffentlichen Prereleases **Glide 1.0.2** (Tag `v1.0.2`, 23.11.2026). Die technischen Vorlagen für Paketmanager (Homebrew, winget) sind mit verifizierten Prüfsummen vorbereitet; ihre Einreichung in externe Kataloge bleibt nach Inhaberentscheidung I3 (D43) dem Inhaber vorbehalten. Nachfolgende Weiterentwicklungen (Glide Bento Box System 0.1.0, V1.87) gehören zur Post-1.0-Roadmap.

Tracking-Issue: [GitHub Issue #129](https://github.com/n05a-design/glide-to-do/issues/129)

---

## 1. Strategischer Schnittpunkt: Was gehört in Version 1.0 (und was nicht)?

Um nicht endlos weiterzuentwickeln, wird der Umfang für **Version 1.0** strikt auf die Kernanforderungen für einen erstklassigen ersten öffentlichen Auftritt begrenzt.

```mermaid
flowchart TD
    subgraph V1 ["Glide Version 1.0 (Scope Freeze / D93)"]
        S["1. Agenten-Skill komplett<br/>(K4 Bilder/Anhänge + K5 Verteilung)<br/><b>✅ ERLEDIGT (PR #130)</b>"]
        I["2. Mehrsprachigkeit<br/>(vollständige Oberfläche DE/EN)<br/><b>✅ ERLEDIGT (V1.70–V1.81)</b>"]
        P["3. Paketierung & Installer<br/>(macOS DMG / Windows Setup.exe)<br/><b>✅ ERLEDIGT (PR #135)</b>"]
        M["4. Paketmanager-Einbindung<br/>(Homebrew Cask + winget Manifest)<br/><b>◐ VORLAGEN BEREIT (I3 / D43)</b>"]
        Q["5. Grüne CI-Vollmatrix & Release Cut<br/>(macOS arm64, Windows x64, Linux)<br/><b>✅ PRERELEASE V1.0.2 VERÖFFENTLICHT</b>"]
    end

    subgraph POST ["Version 1.1+ / Spätere Versionen"]
                CAL["CalDAV / Kalender-Sync"]
        LANG["Weitere Sprachen (FR, ES, ...)"]
        MOB["Mobile Apps / Cloud-Option"]
    end

    V1 -.->|Release Cut v1.0.0| POST
```

### Der verbindliche Soll-Umfang (Must-Haves für v1.0)
1. **Vollständiger Agenten-Skill `glide-to-do` (✅ Abgeschlossen):**
   - K1–K3: Austauschformat 2, Labels, Vorsicherung, Markdown, Ordnerarten, Wiederholungen, Erinnerungen.
   - **K4 (Bilder & Anhänge):** ZIP-Container (`.glideexchange`/`.zip`), Zip-Slip-Schutz, Anhänge für Aufgaben/Listen/Ordner in `ATTACHMENTS_DIR`, Galerielisten, Seiten-Cover, Markdown-Bildauflösung, Export (`write_exchange_package`), Rollback-Bereinigung.
   - **K5 (Ökosystem & Verteilung):** `MANIFEST.json`, `VERTEILUNG.md`, Desktop-Menüaktion `export_agent_skill`, Workflow-Paketierung in GitHub Release-Assets (`glide-to-do-skill-v$VERSION.zip`).
2. **Mehrsprachigkeit (i18n: Deutsch & Englisch) (✅ abgeschlossen):**
   - Soll: Komplette App-Oberfläche umschaltbar: Automatisch (nach OS), Deutsch, Englisch.
   - Menüs (`desktop_adapter.py`), Werkzeugleiste, Seitenleiste, Kern-Dialoge, Einstellungen, Status- und Fehlermeldungen.
   - Modul `src/glide/i18n.py` (M100) im Glide-System (Standardbibliothek only, Modulbudget-konform).
   - Ist: Die gesamte Oberfläche ist über die Kataloge zweisprachig (Lokalisierungsrunden V1.70–V1.79, Test T335 `test_lokalisierung_d93` mit l1–l8), einschließlich Dialogen, Menüs, Status-, Fehler- und Undo-Texten, Handbuch, Austauschformat und KI-Ausgabe. Seit V1.81 versteht die Schnellerfassung auch englische Eingabewörter (N21). Die menschliche Sicht- und Bedienabnahme bleibt Teil der Freigabe.
3. **Plattformpakete & Installer:**
   - **macOS:** `.app`-Bundle, `.dmg` und `.tar.gz` (Ad-hoc signiert, arm64).
   - **Windows:** Inno-Setup-Installer `Glide-setup.exe` (Startmenü-Icon, saubere Deinstallation, AppUserModelID `Shaye.Glide`, unprivilegiert nach `%LOCALAPPDATA%\Programs\Glide`) + portable `.zip`.
4. **Paketmanager (◐ Vorlagen vorbereitet, noch nicht veröffentlicht):**
   - **Homebrew:** Cask `packaging/homebrew/Casks/glide.rb` im Repository `n05a-design/homebrew-glide`.
   - **winget:** Manifeste `packaging/winget/manifests/s/Shaye/Glide/` für `winget install Shaye.Glide`.
   - Ist: Versionierte Vorlagen sind im Repository vorhanden; ohne öffentliches Release wurden sie nicht in den Tap bzw. das winget-Repository eingereicht.
5. **Qualität und Freigabe (✅ Erster öffentlicher Prerelease veröffentlicht):**
   - Der Quellstand 1.0.2 wurde auf Commit `7dcd8dc04366f88943fa17827882cef4d81421b8` am 23.11.2026 als Git-Tag `v1.0.2` und öffentlicher GitHub-Prerelease mit Windows- und macOS-Paketen veröffentlicht (Workflow #45262980791).
   - Die Grundstufe, CodeQL sowie Linux-/Windows-Vollprüfung und Windows-Paketbau waren auf dem Release-Kandidaten erfolgreich.
   - Der getrennte lokale macOS-Volllauf und native Paketstart sind im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) belegt. Seit 22.11.2026 sind auch die manuell zu startenden UI-Diagnosen und die nativen AT-SPI-/MSAA-Prüfungen auf `main` grün; die echte Screenreader-Sprachausgabe (Orca, NVDA) bleibt zurückgestellt. Die menschliche Sicht- und Bedienabnahme wurde am 23.11.2026 positiv bestätigt.
   - Öffentliche Paketmanager-Einreichungen (Homebrew, winget) bleiben nach Inhabervorbehalt Tor I3 (D43) zurückgestellt, bis kommerzielle Codesignatur-Zertifikate vorliegen. Die Vorlagen im Repository sind vollständig vorbereitet.

> [!NOTE]
> **Glide Shell abgeschlossen:** Das Unterpaket `glide_shell` (Shell 0.6.2) mit Demonstrationshost, Referenzhost (T337), Selbsttest (13/13, T333), Anleitung, KI-Handbuch und den Bausteinen aus D94–D98 ist in V1.65–V1.69 geliefert; WA-49 (importfreie App-Schicht) ist mit V1.83 abgeschlossen; Befehlsverlauf und App-Host schließen mit V1.84 die Konzeptphasen 4 und 5 (D99), dazu eine Anleitung für KI-Agenten in neuen Projekten. Weitere Shell-Arbeit entsteht nur noch aus konkretem Bedarf eines Folgeprojekts.

> [!IMPORTANT]
> **Was bewusst NICHT in Version 1.0 kommt (Post-1.0):**
> Zusätzliche Sprachen jenseits DE/EN, externe Kalendersynchronisation (CalDAV) oder Plugin-Systeme werden bis nach Version 1.0 zurückgestellt.

---

## 2. Die vier Etappen bis zum Release v1.0

### Etappe 1: Agenten-Skill komplettieren (Paket K4 & K5) – ✅ ERLEDIGT
- **K4 (Bilder und Dateianhänge im Austausch):**
  - ZIP-Container-Erkennung mit Zip-Slip-Schutz (`inspect_exchange_archive`).
  - Physischer Import von Anhängen für Ordner, Listen, Aufgaben in `ATTACHMENTS_DIR`.
  - Galerielisten (`list_kind: "gallery"`), Cover (`cover`), Markdown-Bildauflösung.
  - Paketausgabe (`write_exchange_package`) und atomare Rollback-Bereinigung.
- **K5 (Verteilung):**
  - `MANIFEST.json` mit Hashes aller 18 Skill-Dateien.
  - `VERTEILUNG.md` für Claude Desktop, Cursor, Gemini CLI, Web-LLMs.
  - App-Menüfunktion `export_agent_skill`.
  - GitHub Actions Workflow packt Skill-ZIP mit Prüfsummen.
- **Nachweis:** Integrationstest T328 (`test_austausch_k4.py`, 9/9 OK), Werkzeugtest T321 (18/18 OK), PR #130 gemergt.

### Etappe 2: Mehrsprachigkeit (i18n: Deutsch / Englisch) – ✅ ERLEDIGT
- **Architektur:**
  - Neues leichtgewichtiges Modul `src/glide/i18n.py` (M100) im Glide-System (Standardbibliothek only, Modulbudget max. 50 Zeilen je Funktion, WA-50 konform).
  - Strukturierte Übersetzungskataloge: `src/glide/resources/locales/de.json` und `src/glide/resources/locales/en.json`.
  - Robuster Aufruf: `t(key, default, **kwargs)` mit sicherer Formatierung (`safe_format`).
  - Einstellungsdialog: Dropdown zur Sprachauswahl (`Automatisch (System)`, `Deutsch`, `English`), persistiert in `settings.json` als `language`.
- **Tatsächlicher Übersetzungsumfang:**
  - Vollständige Oberfläche in Deutsch und Englisch; Austauschformat, Systemlabels und KI-Ausgabe lesen sich auch englisch (V1.78), Startseite und Vorlagen zweisprachig (V1.79), Showcase in beiden Sprachen.
  - Schnellerfassung mit englischen und deutschen Eingabewörtern (V1.81, N21).
  - `test_i18n.py` prüft Katalogparität, Platzhalter, direkt verwendete Übersetzungsschlüssel und dynamische Schlüssel; T335 prüft die Lokalisierungsfälle l1–l8.
- **Nachweis:**
  - Test T329 (`test_i18n.py`): Spracherkennung, Auflösung, Fallbacks, Schlüssel- und Platzhalterparität zwischen `de.json` und `en.json`, WA-50-Budget.
  - Werkzeugtest `test_modulbudget.py` um `i18n.py` erweitert.
  - Systemregister auf V1.42 angehoben; `test_i18n.py` besteht mit 13/13 Tests.
  - CI-Grundstufe und Vollläufe der Lokalisierungsrunden sind im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) belegt.

### Etappe 3: Paketbau, Installer & Paketmanager-Vorbereitung – ✅ TECHNISCH VORBEREITET; EINREICHUNG OFFEN
- **macOS:**
  - DMG-Erzeugung in `.github/workflows/macos-paket.yml` verifiziert.
  - Homebrew-Cask `packaging/homebrew/Casks/glide.rb` folgt der aktuellen App-Version (Prüfsumme bleibt Platzhalter bis zum Release).
- **Windows:**
  - Inno-Setup-Skript `packaging/windows/glide_setup.iss` für unprivilegierte Benutzer-Installation nach `%LOCALAPPDATA%\Programs\Glide`, Startmenüeintrag (`AppUserModelID: "Shaye.Glide"`), Sprachunterstützung (DE/EN) und saubere Deinstallation ohne Nutzerdatenverlust.
  - Build-Schritt in `.github/workflows/windows-paket.yml` verankert (Erzeugung von `Glide-$version-windows-x64-setup.exe` samt SHA-256 und Artefakt-Upload).
  - Release-Workflow `.github/workflows/release.yml` um Installer-Einbindung und Download-Tabelleneintrag erweitert.
  - winget-Manifeste unter `packaging/winget/manifests/s/Shaye/Glide/<Version>/` (nur der aktuelle Stand) auf `InstallerType: inno` und zweisprachige Metadaten (de-DE, en-US) umgestellt.

### Etappe 4: Release Cut, GitHub-Release & Veröffentlichung – ✅ ERSTER ÖFFENTLICHER PRERELEASE V1.0.2 VERÖFFENTLICHT
- **Versionierung & Release-Cut:**
  - Anheben der Version auf `1.0.2` (über `scripts/pflege/versionswechsel.py 1.0.2 22.11.2026`).
  - Beim Release-Cut am 23.11.2026 stand das Systemregister auf V1.86 (100 Module M001–M100, 340 Testdateien T001–T340); aktueller Stand auf `main` ist V1.87 (Glide Bento 0.1.0).
  - Standprüfung (154 Dokumente, 0 Befunde) und Lieferabgleich `abgleich_07.py` (0 Abweichungen).
  - GitHub Actions `release.yml` baute auf Tag `v1.0.2` (Commit `7dcd8dc04366f88943fa17827882cef4d81421b8`, Workflow #45262980791) alle 5 offiziellen Artefakte (Windows Setup & Portable, macOS DMG & TAR, Agent-Skill ZIP) samt SHA-256-Digests.
- **Veröffentlichung & Tor-Status:**
  - ✅ **GitHub Prerelease v1.0.2:** Am 23.11.2026 offiziell publiziert mit allen Binärartefakten.
  - ◐ **Paketmanager (Tor 6):** Versionierte Vorlagen mit verifizierten Prüfsummen liegen im Repository bereit (`packaging/homebrew/Casks/glide.rb`, `packaging/winget/`). Die tatsächliche Einreichung in externe Kataloge bleibt nach Inhaberentscheidung I3 (D43) dem Inhaber vorbehalten.
  - ✅ **Menschliche Abnahme:** Sicht- und Bedienabnahme (Release 1.0, Etappe 2) sowie T340-Regressionen erfolgreich abgeschlossen.

---

## 3. GitHub Issue Tracking (#129)

Statusabgleich vom 24.11.2026: In [Issue #129](https://github.com/n05a-design/glide-to-do/issues/129) sind sämtliche Kern-Tore 1 bis 5 für Glide 1.0.2 erfolgreich erfüllt und verifiziert. Der erste öffentliche Prerelease v1.0.2 ist auf GitHub veröffentlicht. Als einzige nachgelagerte Teilaufgabe verbleibt Tor 6 (Einreichung in externe Paketmanager-Kataloge Homebrew und winget), welche gemäß Architekturentscheidung I3 / D43 als Inhabervorbehalt isoliert ist.

- [x] **1. Agenten-Skill `glide-to-do` (WA-61)** (K1–K5 vollständig abgeschlossen via PR #127, PR #128, PR #130)
- [x] **2. Mehrsprachigkeit (i18n: Deutsch / Englisch)** (vollständige Oberfläche über PR #148, #157, #158 und die Lokalisierungsrunden V1.70–V1.79; englische Schnellerfassung V1.81, PR #186; menschliche Abnahme am 23.11.2026 erfolgreich abgeschlossen)
- [x] **3. Paketierung & Installer – technische Vorbereitung** (macOS-/Windows-Bauwege und Inno-Setup via PR #135; Vorbereitung für Release 1.0.2 technisch verifiziert)
- [x] **4. Qualität, Härtung & menschliche Abnahme** (Menschliche Sicht- und Bedienabnahme am 23.11.2026 positiv abgeschlossen; T340-Regressionstests und Release-Härtung in PR #195 vollständig verifiziert)
- [x] **5. Erster öffentlicher Prerelease Glide 1.0.2** (Tag `v1.0.2` auf Commit `7dcd8dc0` am 23.11.2026 veröffentlicht; alle 5 Assets und SHA-256-Digests online)
- [ ] **6. Externe Paketmanager-Einreichung (I3 / D43)** (Homebrew- und winget-Vorlagen mit echten Prüfsummen bereitgestellt; Einreichung in externe Kataloge bleibt nach I3 dem Inhaber vorbehalten)
