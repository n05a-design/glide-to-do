# GLIDE – PHASE III
## F – Architecture Evolution, WA-39/WA-50 & Product Performance

**Repository:** https://github.com/n05a-design/glide-to-do
**Owner-Freigabe:** Architekturentwicklung
**Rolle:** Softwarearchitektur und produktive Performance

### 1. Arbeitsgrundlage

Verwende die vorhandene Codebasis-Optimierungsrecherche und sämtliche vorbereiteten Prototypen.

Ausgangsbefunde:

- app.pyw: 75.582 Zeilen.
- ListApp: 2.052 Methoden.
- 208 Methoden über dem 50-Zeilen-Budget.
- 237 Methoden ohne self- und Tk-Abhängigkeit.
- 23 noch nicht in Presenter ausgelagerte Startseitenkacheln.
- Vier Dateikennungsvarianten.
- 28 os.replace-Schreibwege.

Diese Werte stammen aus dem Analyse-Stand `287a3a14` und sind vor Beginn gezielt auf Aktualität zu prüfen.

Keine erneute vollständige Architektur-Recherche.

### 2. WA-50-Sperrklinke

Übernimm den vorbereiteten Patch 0003 nach Prüfung gegen den aktuellen Main.

Verhindere weiteres unkontrolliertes Wachstum von ListApp.

Erhalte nachvollziehbare Ausnahmen für bestehende Kompatibilitätsfassaden.

Keine künstliche Aufteilung von Methoden ausschließlich zur Einhaltung von Zeilenbudgets.

Neue Fachlogik gehört in geeignete Module.

### 3. Tk-freie Fachlogik auslagern

Beginne mit den eindeutig abgrenzbaren Kandidaten:

- Settings-Schema.
- Backup-Validierung.
- Importparser.
- Wiederholungsregeln.
- Historiennormalisierung.
- Weitere Fachlogik ohne Widget-Abhängigkeit.

Erhalte bestehende Methoden zunächst als Kompatibilitätsfassaden.

Jede Auslagerung erhält:

- Fachliche Paritätstests.
- Unveränderte Aufrufverträge.
- Fehlerpfadprüfung.
- Vergleich der bisherigen und neuen Ergebnisse.
- Aktualisierte Modul- und Testregistrierung.

Nicht alle 237 Methoden gleichzeitig verschieben.

### 4. WA-39 – Startseiten-Presenter

Verwende den vorhandenen Prototyp:

`prototyp/wa39-home-info-tiles`

Modul:

`home_info_tiles.py`

Bereits vorbereitet:

- Projekte.
- Schnellerfassung.
- Wissen.
- KI.
- Impuls.

Das vorhandene Muster aus HomeTaskTiles, TileUI und Commands ist verbindliche Grundlage.

Übernimm zunächst diesen Pilot vollständig:

- Systemregister.
- Modulbudget.
- Unit-Tests.
- Startseiten-Integrationssuiten.
- Lieferabgleich.
- Build-Verträge.
- Native Sichtprüfung.

Fortsetzung in drei Schnitten:

F1 – Text- und Aktionskacheln.

F2 – Kalender, Fortschritt, Statistik und weitere Visualisierungen.

F3 – Gismo, Galerie, Zeichnungen und Pinnwände.

Ziel ist eine kompakte, verständliche _render_home-Orchestrierung.

Die vorgeschlagene Größenordnung unter 300 Zeilen ist ein Architekturziel, kein Anlass zur künstlichen Codeverschiebung.

IDs, Reihenfolge, Aktionen, Retention, gespeicherte Layouts, Bento-Komposition und Nutzerkonfiguration bleiben erhalten.

### 5. Gemeinsame Dateisignatur

Entwickle einen zentralen Identitätsvertrag für die vier vorhandenen Varianten.

Unterscheide ausdrücklich:

- Dateiidentität.
- Pfadidentität.
- Geöffnetes Handle.
- Metadaten.
- SHA-256-Inhaltsintegrität.
- Änderung während der Verarbeitung.

PR #216 bleibt maßgebliche Sicherheitsgrundlage.

Der SHA-256-Schutz ausgewählter Anhänge darf durch die Vereinheitlichung nicht verloren gehen.

Native Windows-Gegenproben erhalten.

### 6. Atomare Schreibwege

Erstelle einen gemeinsamen, schrittweise adoptierbaren Vertrag für atomare Schreibvorgänge.

Berücksichtige:

- Bytes.
- Text.
- JSON.
- fsync.
- Windows-Retry.
- Temp-Dateien.
- Fehlerbereinigung.
- Datenintegrität.
- Bestehende Testfassaden.

Keine gleichzeitige Migration sämtlicher 28 Schreibwege.

Beginne mit einem klar abgegrenzten Pilot und vollständiger Rot-/Grün-Absicherung.

### 7. Heute-Zählung optimieren

Der Profiling-Bericht zeigt eine unnötige vollständige Sortierung für count_today_view.

Entwickle eine reine Zählprojektion ohne unnötige Rangfolge.

D14 bleibt fachlich unverändert.

Prüfe Gleichheit zur bisherigen Auswertung mit synthetischen Beständen:

- Archivierte und erledigte Aufgaben.
- Wiederholungen.
- Fälligkeiten.
- Unteraufgaben.
- Tagesplanung.
- Filter.
- Zeitzonen.
- Undo/Redo.
- Import und Restore.

Miss den tatsächlichen Gewinn bei 1.000, 5.000 und 10.000 Punkten.

Python 3.14 ist die maßgebliche Produktionsvergleichsbasis.

Keine Optimierung zulasten der Aktualität der Seitenleisten-Zahl.

### 8. Architektur- und Produktgrenzen

Keine Neuentwicklung von Glide.

Keine ungefragte Änderung bestehender Dateiformate.

Keine neuen Runtime-Abhängigkeiten.

Keine Veränderung der sichtbaren Produkterfahrung durch reine Refactorings.

Keine erneute Implementierung des verworfenen Vorlagen-Cache-Prototyps.

### 9. Abhängigkeiten

Produktive Auslagerungen erst auf Grundlage der abgeschlossenen relevanten Fehlerkorrekturen aus Auftrag D.

Startseiten-Presenter mit Auftrag E abstimmen, damit DPI- und Designänderungen nicht mit parallelen Renderer-Umbauten kollidieren.

Systemregister und Versionspflege zentral mit Auftrag A koordinieren.

### 10. Abschluss je Architekturschnitt

Dokumentiere:

- Ausgangsgröße.
- Neue Modulgrenzen.
- Veränderte Methodenanzahl.
- Budgetentwicklung.
- Fachliche Parität.
- Performance-Vergleich.
- Testabdeckung.
- Lieferparität.
- Verbleibende technische Schulden.
- Native Sichtnachweise, soweit betroffen.
- 22-Punkte-Abschlussprüfung.

Alle dauerhaften Ergebnisse und Git-Bundles in OneDrive sichern.

Keine eigenständigen Merges oder Releases.
